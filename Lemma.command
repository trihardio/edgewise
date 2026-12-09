#!/bin/bash
# Double-click to open Lemma: installs what is missing (it asks first), then opens the app. Logic: scripts/launch.sh.
exec bash "$(dirname "$0")/scripts/launch.sh"
