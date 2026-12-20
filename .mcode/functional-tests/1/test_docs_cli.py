import glob, os, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
def run(*a):
    return subprocess.run([sys.executable, *a], cwd=ROOT, capture_output=True, text=True, timeout=120)
def test_help_documents_flags():
    r = run("vimtut.py", "--help")
    assert r.returncode == 0 and "--progress N" in r.stdout and "--reset" in r.stdout
def test_lesson_counts():
    assert len(glob.glob(f"{ROOT}/lessons/*.json")) == 25
    assert len(glob.glob(f"{ROOT}/lessons/advanced/*.json")) == 7
def test_doc_paths_exist():
    for p in ["vimtut.py","lessons/the_exit.json","lessons/navigation_hjkl.json","workspace/.vimrc","workspace/current_task.txt","README.md","QUICK_START.md","tests/run_all_tests.py","tests/internal/test_validation.py","tests/internal/test_lessons.py"]:
        assert os.path.exists(f"{ROOT}/{p}"), p
def test_run_all_tests_runs():
    r = run("-m", "tests.run_all_tests")
    assert "Ran 31 tests" in r.stderr + r.stdout
