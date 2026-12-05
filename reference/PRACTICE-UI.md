# Practice pause overlay controls

The pause overlay calls the same mode transition as the gameplay layer.
`onPracticeMode` requests true, `onNormalMode` requests false, and both
subsequently enter the resume callback. Resume asks the current PlayLayer
to resume before removing the overlay. Restart calls resume, reacquires
the current PlayLayer, resets the level, then removes the overlay.
`onAutoCheck` reads and negates the manager setting. It does not directly
place or delete a checkpoint.

The factory allocates and value-initializes the overlay, calls the virtual
initializer and autoreleases the result on success; a failed initializer
deletes it and returns null. The constructor, destructor variants, and
key-back and ownership thunks match; the primary key-back callback is
empty. The match also includes the small sound, help, edit and quit
callbacks on the same overlay. The layout builder and progress bars
remain imported. The practice differential exercises the core buttons
against controlled gameplay callbacks, checking ordering and both
transitions of the automatic checkpoint setting. See
[gameplay HUD behavior](PRACTICE-RESTORE.md) for the separate in-level
checkpoint menu and the real matched pause/resume entry points.
