**Step 1**:
```
docker run --rm -it -v D:/Wrishav/track-and-count/mediamtx.yml:/mediamtx.yml -p 18554:18554 bluenviron/mediamtx:latest-ffmpeg
```

**Step 2**:
```
ffmpeg -re -stream_loop -1 -i D:/Wrishav/track-and-count/vid2.mp4 -c copy -f rtsp -rtsp_transport tcp rtsp://Localhost:18554/mystream -loglevel verbose
```
