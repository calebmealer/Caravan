#!/bin/sh
# Installs Godot for working on the Godot version of the game (the godot/ folder).
#   sh tools/godot_setup.sh             the editor, as /usr/local/bin/godot
#   sh tools/godot_setup.sh templates   also the web export templates (a 1.3 GB download)
set -e
VERSION=4.8
if [ ! -x /usr/local/bin/godot ]; then
    curl -sSL -o /tmp/godot.zip "https://downloads.godotengine.org/?version=$VERSION&flavor=stable&slug=linux.x86_64.zip&platform=linux.64"
    unzip -o -q /tmp/godot.zip -d /opt/godot
    ln -sf "/opt/godot/Godot_v$VERSION-stable_linux.x86_64" /usr/local/bin/godot
    rm -f /tmp/godot.zip
fi
if [ "$1" = "templates" ] && [ ! -f "$HOME/.local/share/godot/export_templates/$VERSION.stable/web_nothreads_release.zip" ]; then
    curl -sSL -o /tmp/templates.tpz "https://downloads.godotengine.org/?version=$VERSION&flavor=stable&slug=export_templates.tpz&platform=templates"
    mkdir -p "$HOME/.local/share/godot/export_templates/$VERSION.stable"
    unzip -o -q -j /tmp/templates.tpz templates/web_nothreads_release.zip templates/web_nothreads_debug.zip templates/version.txt -d "$HOME/.local/share/godot/export_templates/$VERSION.stable"
    rm -f /tmp/templates.tpz
fi
godot --headless --version
