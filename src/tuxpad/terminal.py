import shutil, subprocess, os

def launch(directory, command=None):
    candidates = [('konsole', ['--hold', '-e']), ('gnome-terminal', ['--']), ('xfce4-terminal', ['-x']), ('mate-terminal', ['-x']), ('qterminal', ['-e']), ('xterm', ['-hold', '-e'])]
    desktop = os.environ.get('XDG_CURRENT_DESKTOP', '').lower()
    preferred = next((v for k,v in [('kde','konsole'),('gnome','gnome-terminal'),('xfce','xfce4-terminal'),('mate','mate-terminal'),('lxqt','qterminal'),('cinnamon','gnome-terminal')] if k in desktop), '')
    candidates.sort(key=lambda item: item[0] != preferred)
    for name, flags in candidates:
        exe = shutil.which(name)
        if exe:
            subprocess.Popen([exe] + (flags + list(command) if command else []), cwd=directory, start_new_session=True)
            return
    raise OSError('No supported terminal installed.')
