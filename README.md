# ZMB · Last Train
Original three-part mystery pilot. This branch replaces the old pipeline. No Instagram publishing.
The Town studio workflow runs an audio audition on branch push. Disable audio_only in manual dispatch for a 540×960 24 fps illustrated short.
The scheduled job only runs on the default branch and counts successful scheduled runs for three episodes.
This is a finite pilot. Block and town are two treatments of the same 2D rig.
Audio uses Kokoro am_michael, token timings, variable pauses and an original synthetic score with sidechain compression.
Download the artifact and check voice, subtitles, effects and action against the script before release.
Optional IG_USER_ID and IG_ACCESS_TOKEN enable read-only Reel comparisons when permitted. India search trends are separate from Instagram.
For local timing checks only, use python studio.py 1 block --test with FFmpeg including flite, DejaVu, numpy and Pillow. Test voice and token timing are substitutes. Production dependencies are in the workflow.

## Audio review
Run python mastering.py 1 with the workflow dependencies. Compare voice.wav to master.m4a using headphones. Listen for cut consonants, repeated breaths, sentence endings, harsh transients, and music masking quiet words. Check music.wav and effects.wav separately. Reject unnatural delivery even if levels.json passes. The internal target is -16 LUFS, -2.5 dBTP before AAC, verified again after decoding. No video generation service is used. Kokoro generates only speech.
