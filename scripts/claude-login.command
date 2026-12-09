#!/bin/bash
# The Mac app's "Sign in to Claude" button opens this in Terminal: install Claude Code if missing (asks), then sign in.
exec bash "$(dirname "$0")/launch.sh" login
