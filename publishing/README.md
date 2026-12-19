# Via Sacra video originals

Original MP4s live on the Via Sacra Google Workspace Drive (calendar@via-sacra.org). This directory holds the numbered catalog only. Keep the Drive files private; GitHub contains file IDs, not credentials or video bytes.

For the publishing service on Railway:
1. Read `video-catalog.json` from the main branch and select an episode with include_in_video_queue=true. Use episode ID for deduplication. Never mark published before Meta confirms success.
2. Grant a dedicated Google service account read access to the video folder (or each file, if folder sharing is restricted). Store its JSON key securely as a Railway secret, never in Git. Enable Drive API in its Google Cloud project. An alternative is an authorized OAuth refresh token for the Via Sacra account.
3. Download each original through the authenticated Drive API `GET https://www.googleapis.com/drive/v3/files/{drive_file_id}?alt=media`. Verify byte count against the catalog and upload the binary to the Meta video publishing endpoint. For an Instagram URL-based upload, use a temporary media URL or an authenticated download followed by upload to supported media storage. A Drive preview link is not a direct video URL.
4. Only publish when the publishing workflow explicitly authorizes it. Episode 006 is archived and excluded because prayers use stills/carousels.

For future episodes, upload the last approved MP4 to the same Drive folder and update this JSON with its stable episode number, file ID, and size. Do not copy MP4s into Git. This is a catalog, not a publication receipt. The Railway Drive credential and video uploader must be configured separately.
