#!/bin/bash
set -eu
umask 077
export PATH="/opt/homebrew/bin:/usr/local/bin:/Library/Frameworks/Python.framework/Versions/3.12/bin:/usr/bin:/bin"
cd "$(dirname "$0")/ml-service"
fail() {
    /usr/bin/osascript -e 'display alert "Setup could not finish" message "Check Python 3.12 and internet access for the first installation. No dataset is needed during setup."'
    exit 1
}
envdir="$HOME/Library/Application Support/VidyutSentinel/python-312"
if [ ! -x "$envdir/bin/python" ]; then
    command -v python3.12 >/dev/null || fail
    python3.12 -I -m venv "$envdir" || fail
fi
py="$envdir/bin/python"
if ! "$py" -I -c 'import pyarrow,sklearn; assert pyarrow.__version__=="24.0.0" and sklearn.__version__=="1.6.1"' 2>/dev/null; then
    echo "Preparing local analysis tools. The first setup requires internet access."
    "$py" -I -m pip --isolated install --only-binary=:all: --disable-pip-version-check -r requirements-ml.txt pyarrow==24.0.0 || fail
fi
if [ "${1:-}" = "--evaluate" ]; then
    export VIDYUT_EVALUATE=1
    set -- --terminal
else
    unset VIDYUT_EVALUATE
fi
if [ "${1:-}" = "--terminal" ]; then
    exec "$py" -I -B -c 'import runpy,sys,os; sys.path.insert(0,os.getcwd()); runpy.run_module("app.terminal",run_name="__main__")'
fi
echo "Ready for private analysis. Follow the Mac dialogs."
exec "$py" -I -B -c 'import runpy,sys,os; sys.path.insert(0,os.getcwd()); runpy.run_module("app.desktop",run_name="__main__")'
