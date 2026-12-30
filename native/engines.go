package main

import (
	"archive/zip"
	"context"
	"crypto/sha256"
	_ "embed"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"sync"
	"time"
)

//go:embed engines.json
var engineLock []byte

type archive struct {
	URL, SHA256 string
	Size        int64
}
type engines struct{ python, parcad string }

func engineHome() (string, error) {
	r, e := store()
	if e != nil {
		return "", e
	}
	defer r.Close()
	return filepath.Join(filepath.Dir(r.Name()), "Engines", digest(engineLock)[:16]), nil
}
func paths(home string) engines {
	return engines{filepath.Join(home, "py", "python.exe"), filepath.Join(home, "parcad-cli-x86_64-pc-windows-msvc", "parcad.exe")}
}
func installed() (engines, error) {
	if runtime.GOOS != "windows" { // development harness only
		py, e := exec.LookPath("python")
		pc := os.Getenv("XEL_TEST_PARCAD")
		if e == nil && filepath.IsAbs(pc) {
			return engines{py, pc}, nil
		}
		return engines{}, errors.New("Windows x64 required")
	}
	home, e := engineHome()
	if e != nil {
		return engines{}, e
	}
	eng := paths(home)
	for _, p := range []string{eng.python, eng.parcad, filepath.Join(home, "ready")} {
		if st, e := os.Stat(p); e != nil || !st.Mode().IsRegular() {
			return engines{}, errors.New("Call cad_setup until ready, then retry cad_part")
		}
	}
	return eng, nil
}

func (a archive) verify(path string) bool {
	f, e := os.Open(path)
	if e != nil {
		return false
	}
	defer f.Close()
	h := sha256.New()
	n, e := io.Copy(h, io.LimitReader(f, a.Size+1))
	return e == nil && n == a.Size && fmt.Sprintf("%x", h.Sum(nil)) == a.SHA256
}

func (a archive) fetch(cache string) error {
	path := filepath.Join(cache, a.SHA256)
	if a.verify(path) {
		return nil
	}
	tmp, e := os.CreateTemp(cache, "partial-")
	if e != nil {
		return e
	}
	defer os.Remove(tmp.Name())
	defer tmp.Close()
	client := http.Client{Timeout: 12 * time.Minute}
	resp, e := client.Get(a.URL)
	if e != nil {
		return e
	}
	defer resp.Body.Close()
	if resp.StatusCode != 200 {
		return fmt.Errorf("%s returned %d", filepath.Base(a.URL), resp.StatusCode)
	}
	_, e = io.Copy(tmp, io.LimitReader(resp.Body, a.Size+1))
	if e != nil {
		return e
	}
	if e = tmp.Close(); e != nil {
		return e
	}
	if !a.verify(tmp.Name()) {
		return fmt.Errorf("Size or SHA-256 mismatch for %s", filepath.Base(a.URL))
	}
	return os.Rename(tmp.Name(), path)
}

func extract(path, dir string) error {
	z, e := zip.OpenReader(path)
	if e != nil {
		return e
	}
	defer z.Close()
	if e = os.MkdirAll(dir, 0700); e != nil {
		return e
	}
	r, e := os.OpenRoot(dir)
	if e != nil {
		return e
	}
	defer r.Close()
	for _, f := range z.File {
		if f.FileInfo().IsDir() {
			continue
		}
		name := filepath.FromSlash(f.Name)
		if !filepath.IsLocal(name) || !f.Mode().IsRegular() {
			return invalid
		}
		if e = r.MkdirAll(filepath.Dir(name), 0700); e != nil {
			return e
		}
		if e = func() error {
			in, e := f.Open()
			if e != nil {
				return e
			}
			defer in.Close()
			out, e := r.OpenFile(name, os.O_CREATE|os.O_TRUNC|os.O_WRONLY, 0600)
			if e != nil {
				return e
			}
			_, e = io.Copy(out, in)
			c := out.Close()
			if e != nil {
				return e
			}
			return c
		}(); e != nil {
			return e
		}
	}
	return nil
}

func provision() error {
	if _, e := installed(); e == nil {
		return nil
	}
	if runtime.GOOS != "windows" {
		return errors.New("Configure the development test engines")
	}
	home, e := engineHome()
	if e != nil {
		return e
	}
	cache := home + ".downloads"
	if e = os.MkdirAll(cache, 0700); e != nil {
		return e
	}
	var packages []archive
	if json.Unmarshal(engineLock, &packages) != nil || len(packages) < 3 {
		return invalid
	}
	var wg sync.WaitGroup
	slots := make(chan bool, 5)
	failures := make(chan error, len(packages))
	for _, a := range packages {
		slots <- true
		wg.Go(func() {
			defer func() { <-slots }()
			if e := a.fetch(cache); e != nil {
				failures <- e
			}
		})
	}
	wg.Wait()
	close(failures)
	if e = <-failures; e != nil {
		return e
	}
	stage, e := os.MkdirTemp(filepath.Dir(home), "cad-")
	if e != nil {
		return e
	}
	defer os.RemoveAll(stage)
	for i, a := range packages {
		dst := filepath.Join(stage, "py", "Lib", "site-packages")
		if i == 0 {
			dst = filepath.Join(stage, "py")
		} else if i == 1 {
			dst = stage
		}
		p := filepath.Join(cache, a.SHA256)
		if !a.verify(p) {
			return errors.New("CAD download changed during setup")
		}
		if e = extract(p, dst); e != nil {
			return fmt.Errorf("Unpack %s: %w", filepath.Base(a.URL), e)
		}
	}
	if e = os.WriteFile(filepath.Join(stage, "py", "python312._pth"), []byte("python312.zip\n.\nLib/site-packages\nimport site\n"), 0600); e != nil {
		return e
	}
	eng := paths(stage)
	ctx, cancel := context.WithTimeout(context.Background(), 90*time.Second)
	defer cancel()
	for _, cmd := range []*exec.Cmd{exec.CommandContext(ctx, eng.python, "-I", "-c", "import cadquery as c, shapely, skfem, scipy.sparse.linalg, fcl; assert fcl.BVHModel; assert c.Workplane().box(1,1,1).val().isValid()"), exec.CommandContext(ctx, eng.parcad, "--version")} {
		cmd.Dir = stage
		if b, e := cmd.CombinedOutput(); e != nil {
			return fmt.Errorf("Engine startup: %w %s", e, strings.TrimSpace(string(b)))
		}
	}
	if e = os.WriteFile(filepath.Join(stage, "ready"), engineLock, 0600); e != nil {
		return e
	}
	if e = publishEngine(stage, home); e != nil {
		if _, err := installed(); err != nil {
			return e
		}
	}
	os.RemoveAll(cache)
	return nil
}

// Executable mappings and antivirus handles may briefly outlive the startup probe.
// Retry the atomic rename only. Never remove an existing installation.
func publishEngine(stage, home string) error {
	for attempt := 0; ; attempt++ {
		err := os.Rename(stage, home)
		if err == nil || runtime.GOOS != "windows" || attempt >= 14 {
			return err
		}
		if _, check := os.Stat(home); !os.IsNotExist(check) {
			return err
		}
		time.Sleep(time.Duration(min(100*(attempt+1), 750)) * time.Millisecond)
	}
}

// Setup continues between short MCP calls. A restarted server reuses verified downloads.
var setupMu sync.Mutex
var setupDone chan struct{}
var setupErr error

func setupCall() (M, error) {
	if _, e := installed(); e != nil {
		setupMu.Lock()
		if setupDone == nil {
			setupDone = make(chan struct{})
			go func() { err := provision(); setupMu.Lock(); defer setupMu.Unlock(); setupErr = err; close(setupDone) }()
		}
		done := setupDone
		setupMu.Unlock()
		select {
		case <-done:
			setupMu.Lock()
			defer setupMu.Unlock()
			if done == setupDone && setupErr != nil {
				setupDone = nil
				return nil, setupErr
			}
		case <-time.After(12 * time.Second):
			return cadResult(M{"ready": false, "next": "Setup in progress. Call cad_setup again."}), nil
		}
	}
	if _, e := installed(); e != nil {
		return nil, e
	}
	return cadResult(M{"ready": true, "engines": []string{"ParCAD 0.0.95", "CadQuery 2.7.0", "scikit-fem 12.0.2", "SciPy 1.17.0", "Shapely 2.1.2"}}), nil
}

// Fetch the unmodified portable slicer only when a manufacturing trial requests it.
// A fresh job receives only trusted Xel plates, never user-supplied profiles or scripts.
func slicerPath() (string, error) {
	if runtime.GOOS != "windows" {
		path := os.Getenv("XEL_TEST_SLICER")
		if filepath.IsAbs(path) {
			return path, nil
		}
		return "", errors.New("Set XEL_TEST_SLICER for development")
	}
	a := archive{URL: "https://github.com/prusa3d/PrusaSlicer/releases/download/version_2.8.1/PrusaSlicer-2.8.1%2Bwin64-202409181359.zip", Size: 83934503, SHA256: "c75b640aaf5e1fab0b2d06425b538ea6e9631a6e7c76dc8c481bf410f13d6983"}
	return portableEngine(a, "Slicing", "PrusaSlicer-2.8.1+win64-202409181359", "prusa-slicer-console.exe")
}

func blenderPath() (string, error) {
	if runtime.GOOS != "windows" {
		return exec.LookPath("blender")
	}
	a := archive{URL: "https://download.blender.org/release/Blender4.5/blender-4.5.18-windows-x64.zip", Size: 398359975, SHA256: "a30713554b8fe83e92114d7792a75cbc5204333b6edd886852c82195572a6c34"}
	return portableEngine(a, "Rendering", "blender-4.5.18-windows-x64", "blender.exe")
}

func portableEngine(a archive, folder, distribution, program string) (string, error) {
	h, e := engineHome()
	if e != nil {
		return "", e
	}
	cache := filepath.Join(filepath.Dir(h), folder)
	home := filepath.Join(cache, a.SHA256[:16])
	bin := filepath.Join(home, distribution, program)
	if info, e := os.Stat(bin); e == nil && info.Mode().IsRegular() {
		return bin, nil
	}
	if e = os.MkdirAll(cache, 0700); e != nil {
		return "", e
	}
	if e = a.fetch(cache); e != nil {
		return "", fmt.Errorf("%s setup: %w", program, e)
	}
	stage, e := os.MkdirTemp(cache, "stage-")
	if e != nil {
		return "", e
	}
	defer os.RemoveAll(stage)
	file := filepath.Join(cache, a.SHA256)
	if !a.verify(file) {
		return "", errors.New("Engine package changed")
	}
	if e = extract(file, stage); e != nil {
		return "", e
	}
	if e = publishEngine(stage, home); e != nil {
		if _, err := os.Stat(bin); err != nil {
			return "", e
		}
	}
	return bin, nil
}
