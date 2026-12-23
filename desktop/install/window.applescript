-- Lays out the mounted install window once; Finder saves it as .DS_Store, which package.js copies into every .dmg.
tell application "Finder"
	tell disk "Lemma"
		open
		set current view of container window to icon view
		set toolbar visible of container window to false
		set statusbar visible of container window to false
		set the bounds of container window to {200, 120, 860, 588}
		set o to the icon view options of container window
		set arrangement of o to not arranged
		set icon size of o to 104
		set text size of o to 13
		set background picture of o to file ".background:background.tiff"
		set position of item "Lemma.app" of container window to {170, 184}
		set position of item "Applications" of container window to {490, 184}
		update without registering applications
		delay 1
		close
	end tell
end tell
