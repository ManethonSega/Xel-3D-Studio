package main

import (
	"bytes"
	"context"
	"embed"
	"encoding/base64"
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"time"
)

//go:embed assembly.py mechanics.py vise.py manufacture.py car.py
var assemblyFiles embed.FS

func assemblySchema() M {
	str := M{"type": "string"}
	num := M{"type": "number"}
	vec := func(n int) M { return M{"type": "array", "minItems": n, "maxItems": n, "items": num} }
	props := M{"name": str, "project": str, "revision": M{"type": "integer", "minimum": 1}, "offset": vec(3), "rotation": vec(4), "insert": M{"type": "string", "enum": []string{"+X", "-X", "+Y", "-Y", "+Z", "-Z"}}}
	return M{
		"action":  M{"type": "string", "enum": []string{"build", "correct", "test", "status", "open"}},
		"kind":    M{"type": "string", "enum": []string{"vise", "custom", "car"}},
		"project": str, "base": M{"type": "integer", "minimum": 1}, "title": str, "job": str,
		"components": M{"type": "array", "minItems": 2, "maxItems": 12, "items": M{"type": "object", "properties": props, "additionalProperties": false, "required": []string{"name", "project", "revision"}}},
		"sequence":   M{"type": "array", "maxItems": 12, "items": str}, "bed": vec(3), "tolerance": num,
		"lead": num, "clearance": num, "maximum": num, "indexError": num, "relief": num,
	}
}

// One bounded local worker. Only the stdio loop touches the pending pointer.
// Results are published through a channel and revisions use the existing stale-edit guard.
type assemblyTask struct {
	id   string
	done chan assemblyAnswer
}
type assemblyAnswer struct {
	result M
	err    error
}

var pendingAssembly *assemblyTask

func assemblyCall(args M) (M, error) {
	action := arg(args, "action")
	if action == "open" {
		if len(args) != 2 {
			return nil, invalid
		}
		return call(M{"name": "open_studio", "arguments": M{"project": args["project"]}})
	}
	if action == "status" {
		if len(args) != 2 || pendingAssembly == nil || pendingAssembly.id != arg(args, "job") {
			return nil, invalid
		}
	} else {
		if action != "build" && action != "correct" && action != "test" {
			return nil, invalid
		}
		if pendingAssembly != nil {
			return nil, fmt.Errorf("Finish assembly first. Request status with job %s", pendingAssembly.id)
		}
		j := &assemblyTask{token(), make(chan assemblyAnswer, 1)}
		pendingAssembly = j
		go func() { res, e := assemble(args); j.done <- assemblyAnswer{res, e} }()
	}
	select {
	case out := <-pendingAssembly.done:
		pendingAssembly = nil
		return out.result, out.err
	case <-time.After(9 * time.Second):
		return cadResult(M{"ready": false, "job": pendingAssembly.id, "next": "Continue assembly with action status and the same job"}), nil
	}
}

func assemble(args M) (M, error) { return assembleVariant(args, nil) }
func assembleVariant(args M, trial *variant) (M, error) {
	eng, e := installed()
	if e != nil {
		return nil, e
	}
	r, e := designRoot()
	if e != nil {
		return nil, e
	}
	defer r.Close()
	title := arg(args, "title")
	project := arg(args, "project")
	action := arg(args, "action")
	var base int
	var spec = M{"kind": "vise", "bed": []int{220, 220, 250}, "tolerance": .1, "lead": 6, "clearance": .48, "relief": 0, "indexError": 0, "maximum": 56, "sequence": []string{"thread", "slide", "stops", "index", "pads", "wheel"}}
	if action != "correct" {
		spec["relief"] = 4.5
	}
	if project != "" {
		m, h, er := latest(r, project)
		if er != nil {
			return nil, er
		}
		if unpack(args["base"], &base) != nil || base != h || m.Revision != base {
			return nil, stale
		}
		if m.Mechanism == nil || m.Mechanism["stepHash"] != m.Asset {
			return nil, invalid
		}
		if len(m.Protected) > 0 && action != "test" {
			return nil, errors.New("Unprotect marked faces before replacing an assembly")
		}
		var ok bool
		spec, ok = m.Mechanism["spec"].(M)
		if !ok {
			return nil, invalid
		}
		if title == "" {
			title = m.Title
		}
		if k := arg(args, "kind"); k != "" && k != spec["kind"] {
			return nil, invalid
		}
	} else if args["base"] != nil {
		return nil, invalid
	}
	allowed := assemblySchema()
	for k, v := range args {
		if allowed[k] == nil || k == "job" {
			return nil, invalid
		}
		switch k {
		case "action", "title", "base", "project":
			continue
		}
		spec[k] = v
	}
	dir, e := os.MkdirTemp("", "xel-assembly-")
	if e != nil {
		return nil, e
	}
	defer os.RemoveAll(dir)
	if spec["kind"] == "custom" {
		var items []map[string]any
		if unpack(spec["components"], &items) != nil || len(items) < 2 || len(items) > 12 {
			return nil, invalid
		}
		order := []string{}
		for i, item := range items {
			var n int
			if unpack(item["revision"], &n) != nil {
				return nil, invalid
			}
			m, er := loadModel(r, arg(item, "project"), n)
			if er != nil {
				return nil, er
			}
			if m.CAD == nil {
				return nil, errors.New("Select a checked cad_part revision for each instance")
			}
			b, er := readAsset(r, m.Asset)
			if er != nil {
				return nil, er
			}
			if er = os.WriteFile(filepath.Join(dir, fmt.Sprintf("input%d.step", i)), b, 0600); er != nil {
				return nil, er
			}
			order = append(order, arg(item, "name"))
		}
		if args["sequence"] == nil && (project == "" || args["components"] != nil) {
			spec["sequence"] = order
		}
		for _, k := range []string{"lead", "clearance", "maximum", "indexError", "relief"} {
			if args[k] != nil {
				return nil, invalid
			}
			delete(spec, k)
		}
		if title == "" {
			title = "Assembly"
		}
	} else if spec["kind"] == "car" {
		for _, k := range []string{"lead", "maximum", "indexError", "sequence", "relief", "components"} {
			if args[k] != nil {
				return nil, invalid
			}
			delete(spec, k)
		}
		if project == "" {
			spec["style"] = "speedster"
		}
		if project == "" && args["clearance"] == nil {
			spec["clearance"] = .7
		}
		if title == "" {
			title = "Pip · toy speedster"
		}
	} else if title == "" {
		title = "Self-centering vise"
	}
	if !titleOK(title) {
		return nil, invalid
	}
	if trial != nil {
		spec["reinforcement"] = trial.value
	}
	payload, e := json.Marshal(M{"spec": spec, "correct": action == "correct"})
	if e != nil || len(payload) > 16384 {
		return nil, invalid
	}
	modules, _ := assemblyFiles.ReadDir(".")
	for _, file := range modules {
		b, er := assemblyFiles.ReadFile(file.Name())
		if er != nil {
			return nil, er
		}
		if er = os.WriteFile(filepath.Join(dir, file.Name()), b, 0600); er != nil {
			return nil, er
		}
	}
	ctx, cancel := context.WithTimeout(context.Background(), 6*time.Minute)
	defer cancel()
	cmd := exec.CommandContext(ctx, eng.python, "-I", "assembly.py", eng.parcad)
	cmd.Dir = dir
	cmd.Stdin = bytes.NewReader(payload)
	for _, key := range []string{"PATH", "SystemRoot", "WINDIR", "TEMP", "TMP", "USERPROFILE", "LOCALAPPDATA", "HOME", "LANG", "LD_LIBRARY_PATH"} {
		if v, ok := os.LookupEnv(key); ok {
			cmd.Env = append(cmd.Env, key+"="+v)
		}
	}
	cmd.Env = append(cmd.Env, "OPENBLAS_NUM_THREADS=1", "OMP_NUM_THREADS=1")
	out, e := cmd.Output()
	if ctx.Err() != nil {
		return nil, errors.New("Assembly worker timed out. No revision saved")
	}
	if e != nil {
		return nil, fmt.Errorf("Local assembly failed: %w", e)
	}
	var report M
	lines := bytes.Split(bytes.TrimSpace(out), []byte("\n"))
	if json.Unmarshal(lines[len(lines)-1], &report) != nil {
		return nil, errors.New("Missing assembly result")
	}
	report["saved"] = false
	if action == "test" || report["passed"] != true {
		return cadResult(report), nil
	}
	step, e := os.ReadFile(filepath.Join(dir, "Assembly.step"))
	if e != nil || digest(step) != report["stepHash"] || len(step) > maxFile {
		return nil, errors.New("Invalid assembly STEP")
	}
	archive, e := os.ReadFile(filepath.Join(dir, "Print.zip"))
	if e != nil || len(archive) > 64<<20 || len(archive) == 0 {
		return nil, errors.New("Manufacturing bundle exceeds 64 MiB")
	}
	if trial != nil {
		trial.step = step
		trial.archive = archive
		trial.mechanism = report
		return nil, nil
	}
	if e = storeAssembly(report, step, archive); e != nil {
		return nil, e
	}
	req := M{"action": "create", "kind": "solid", "format": "step", "asset": digest(step), "title": title, "dimensions": report["dimensions"]}
	if project != "" {
		req = M{"action": "edit", "project": project, "base": base, "title": title, "dimensions": report["dimensions"]}
	}
	result, e := modelWithCAD(req, nil, digest(step), report)
	if e != nil {
		return nil, e
	}
	data := result["structuredContent"].(M)
	data["studioMode"] = "studio"
	data["saved"] = true
	data["passed"] = true
	result["content"] = cadResult(M{"project": data["project"], "revision": data["revision"], "report": report})["content"]
	return result, nil
}
func storeAssembly(report M, step, archive []byte) error {
	var e error
	store := func(b []byte) error { _, err := assetCall(M{"blob": base64.StdEncoding.EncodeToString(b)}); return err }
	if e = store(step); e != nil {
		return e
	}
	report["archiveHash"] = digest(archive)
	var chunks []string
	for len(archive) > 0 {
		i := min(maxFile, len(archive))
		if e = store(archive[:i]); e != nil {
			return e
		}
		chunks = append(chunks, digest(archive[:i]))
		archive = archive[i:]
	}
	report["archive"] = chunks
	report["saved"] = true
	return nil
}
