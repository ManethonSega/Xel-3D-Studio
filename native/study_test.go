package main

import (
	"errors"
	"os"
	"os/exec"
	"syscall"
	"testing"
)

// Inject failures at the boundary between the durable model and visibility
// in the project list. Never add a process exit hook to a shipped binary.
func TestStudyPublication(t *testing.T) {
	request := M{"action": "create", "kind": "box", "title": "Study recovery"}
	if os.Getenv("XEL_STUDY_CRASH_TEST") == "1" {
		_, err := publishModel(request, nil, "", nil, func(m model) error { os.Exit(82); return nil })
		t.Fatalf("did not stop at publication: %v", err)
	}
	t.Setenv("LOCALAPPDATA", t.TempDir())
	prior, err := modelCall(request)
	if err != nil {
		t.Fatal(err)
	}
	id := arg(prior["structuredContent"].(M), "project")
	check := func() {
		list, err := modelCall(M{"action": "list"})
		if err != nil {
			t.Fatal(err)
		}
		rows := list["structuredContent"].(M)["designs"].([]M)
		if len(rows) != 1 || arg(rows[0], "project") != id {
			t.Fatal(rows)
		}
		if _, err = modelCall(M{"action": "open", "project": id}); err != nil {
			t.Fatal(err)
		}
	}
	_, err = publishModel(request, nil, "", nil, func(m model) error { return syscall.ENOSPC })
	if !errors.Is(err, syscall.ENOSPC) {
		t.Fatal(err)
	}
	check()
	child := exec.Command(os.Args[0], "-test.run=^TestStudyPublication$")
	child.Env = append(os.Environ(), "XEL_STUDY_CRASH_TEST=1")
	var exit *exec.ExitError
	if !errors.As(child.Run(), &exit) || exit.ExitCode() != 82 {
		t.Fatal(exit)
	}
	check()
	if _, err = modelCall(request); err != nil {
		t.Fatal(err)
	}
}
