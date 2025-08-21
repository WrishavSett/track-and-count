import os
import cv2

def get_video_info(video_path):
    """
    Prints basic information about a video file.
    """
    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print("Error: Could not open video file.")
        return

    # Get the total number of frames in the video
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    # Get the frames per second (FPS)
    fps = cap.get(cv2.CAP_PROP_FPS)

    # Get the video's width and height
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    print(f"Video file: {video_path}")
    print(f"Total frames: {frame_count}")
    print(f"Frames per second (FPS): {fps:.2f}")
    print(f"Dimensions: {width}x{height}")

    cap.release()

get_video_info("./vid1.mp4")
get_video_info("./vid2.mp4")