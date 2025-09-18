import os
import sys
import cv2
import time
import json
import logging
import requests
from datetime import datetime, timedelta
from ObjectCount import ObjectCounter

# class VideoProcessor:
#     def __init__(self):
#         self.config = {
#             "camera": "PaintCam-process",
#             "camera_id": int("001"),
#             "region_points": [(100, 200), (1180, 200), (1180, 500), (100, 500)],
#             "url": "http://localhost:8000/ai/getcampayload",
#             "logdir": "./logs/",
#             "processed_logdir": "./processed_logs/",
#             "videodir": "./videos/",
#             "model_path": "./models/yolo11n.pt",
#             # ADDED lines 21 through 22 on 20/08/2025 | Choose specific classes or set to None for all
#             "allowed_classes": ["person", "car"],
#         }

class VideoProcessor:
    def __init__(self, camera_id):
        # Load configuration from JSON file
        with open('./src/cameras_config.json', 'r') as f:
            all_configs = json.load(f)
        
        # Get specific camera config
        if camera_id not in all_configs['cameras']:
            raise ValueError(f"Camera {camera_id} not found in configuration")
            
        cam_config = all_configs['cameras'][camera_id]
        
        # Build dynamic config
        self.config = {
            "camera": f"PaintCam-process-{camera_id}",
            "camera_id": cam_config["camera_id"],
            "region_points": cam_config["region_points"],
            "url": "http://localhost:8000/ai/getcampayload",
            "logdir": f"./logs/{camera_id}/",
            "processed_logdir": f"./processed_logs/{camera_id}/",
            "videodir": f"./videos/{camera_id}/",
            "model_path": "./models/yolo11n.pt",
            "allowed_classes": cam_config["allowed_classes"],
        }

        os.makedirs(self.config['logdir'], exist_ok=True)
        os.makedirs(self.config['processed_logdir'], exist_ok=True)

        self.logger = logging.getLogger(self.config['camera'])
        self.logger.setLevel(logging.DEBUG)
        # handler = logging.FileHandler(os.path.join(self.config['logdir'], 'processor.log'))
        # handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        # self.logger.addHandler(handler)

        # ADDED lines 33 through 45 on 20/08/2025 | Serves as replacement for lines 30 through 32
        self.logger = logging.getLogger(self.config['camera'])
        self.logger.setLevel(logging.DEBUG)

        file_handler = logging.FileHandler(os.path.join(self.config['logdir'], 'processor.log'))
        file_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        self.logger.addHandler(file_handler)

        console_handler = logging.StreamHandler()
        console_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        self.logger.addHandler(console_handler)

        self.counter = ObjectCounter(
            show=False,
            region=self.config['region_points'],
            model=self.config['model_path'],
            show_in=False,
            show_out=False,
            verbose=False,
            # conf=0.5,
            # ADDED lines 42 through 43 on 20/08/2025 | Choose specific classes or set to None for all
            allowed_classes=self.config["allowed_classes"]
        )

    # def scan_and_process(self):
    #     """Continuously scans for new videos and processes them."""
    #     try:
    #         while True:
    #             video_files = [f for f in os.listdir(self.config["videodir"]) if f.endswith(".mp4")]

    #             for video_file in sorted(video_files):  # Sort for chronological processing
    #                 video_path = os.path.join(self.config["videodir"], video_file)
    #                 processed_file_path = os.path.join(self.config["processed_logdir"], f"{video_file}.json")

    #                 # Skip already processed videos
    #                 if os.path.exists(processed_file_path):
    #                     print(f"[SKIP] Already processed: {video_file}")
    #                     continue

    #                 # Extract start time from filename
    #                 try:
    #                     basename = os.path.splitext(video_file)[0]
    #                     start_time = datetime.strptime(basename, "%Y%m%d_%H%M%S")
    #                     print(f"[INFO] Checking video: {video_file}, Start Time Parsed: {start_time}")
    #                 except ValueError:
    #                     self.logger.warning(f"Filename format incorrect, skipping: {video_file}")
    #                     continue

    #                 # Skip videos for current or incomplete hour
    #                 now = datetime.now()
    #                 hour_end_time = start_time + timedelta(hours=1, seconds=60)  # Add 60s buffer

    #                 if now < hour_end_time:
    #                     sleep_duration = (hour_end_time - now).total_seconds()
    #                     self.logger.info(f"Skipping {video_file} — still within the hour + 60s buffer. Sleeping for {sleep_duration:.2f} seconds.")
    #                     print("[WAIT] " + f"Skipping {video_file} — still within the hour + 60s buffer. Sleeping for {sleep_duration:.2f} seconds.")
    #                     time.sleep(sleep_duration)
    #                     continue

    #                 # Skip very recent files to ensure .mp4 is fully closed
    #                 if (time.time() - os.path.getmtime(video_path)) < 10:
    #                     self.logger.info(f"Skipping {video_file} — file too recent.")
    #                     continue

    #                 # Process the video
    #                 print(f"[PROCESS] Starting processing for: {video_file}")
    #                 self.logger.info(f"Processing video: {video_path}")
    #                 counts = self.process_video(video_path)

    #                 if counts:
    #                     with open(processed_file_path, "w") as f:
    #                         json.dump(counts, f, indent=4)
    #                     print(f"[SUCCESS] Saved processed data: {processed_file_path}")
    #                     self.logger.info(f"Saved processed data to: {processed_file_path}")

    #                 time.sleep(2)

    #     except KeyboardInterrupt:
    #         print("\n[EXIT] Ctrl+C pressed. Exiting gracefully...")
    #         self.logger.info("KeyboardInterrupt received. Exiting processing loop.")

    # ADDED function: scan_and_process(self) on 21/08/2025 | Serves as replacement for the same
    def scan_and_process(self):
        """Continuously scans for new videos and processes them."""
        try:
            while True:
                # --- Recursively search all dated subfolders ---
                video_files = []
                for root, _, files in os.walk(self.config["videodir"]):
                    for f in files:
                        if f.endswith(".mp4"):
                            video_files.append(os.path.join(root, f))

                for video_path in sorted(video_files):
                    rel_path = os.path.relpath(video_path, self.config["videodir"])
                    processed_file_path = os.path.join(self.config["processed_logdir"], f"{rel_path}.json")

                    os.makedirs(os.path.dirname(processed_file_path), exist_ok=True)

                    # Skip already processed
                    if os.path.exists(processed_file_path):
                        print(f"[SKIP] Already processed: {rel_path}")
                        continue

                    # Extract start time from filename
                    try:
                        basename = os.path.splitext(os.path.basename(video_path))[0]
                        start_time = datetime.strptime(basename, "%Y%m%d_%H%M%S")
                        print(f"[INFO] Checking video: {rel_path}, Start Time Parsed: {start_time}")
                    except ValueError:
                        self.logger.warning(f"Filename format incorrect, skipping: {rel_path}")
                        continue

                    # Skip videos for current or incomplete hour
                    now = datetime.now()
                    hour_end_time = start_time + timedelta(hours=1, seconds=60)  # 60s buffer
                    if now < hour_end_time:
                        sleep_duration = (hour_end_time - now).total_seconds()
                        msg = f"Skipping {rel_path} — still within the hour + 60s buffer. Sleeping {sleep_duration:.2f}s"
                        self.logger.info(msg)
                        print("[WAIT] " + msg)
                        time.sleep(sleep_duration)
                        continue

                    # Skip very recent files to ensure .mp4 is fully closed
                    if (time.time() - os.path.getmtime(video_path)) < 10:
                        self.logger.info(f"Skipping {rel_path} — file too recent.")
                        continue

                    # Process video
                    print(f"[PROCESS] Starting processing for: {rel_path}")
                    self.logger.info(f"Processing video: {video_path}")
                    counts = self.process_video(video_path)

                    if counts:
                        with open(processed_file_path, "w") as f:
                            json.dump(counts, f, indent=4)
                        print(f"[SUCCESS] Saved processed data: {processed_file_path}")
                        self.logger.info(f"Saved processed data to: {processed_file_path}")

                    time.sleep(2)

        except KeyboardInterrupt:
            print("\n[EXIT] Ctrl+C pressed. Exiting gracefully...")
            self.logger.info("KeyboardInterrupt received. Exiting processing loop.")

    def process_video(self, video_path):
        """Processes a single video file and counts objects."""
        try:
            self.counter.reset_count()
            cap = cv2.VideoCapture(video_path)
            starttime = datetime.now().isoformat()

            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                _ = self.counter.count(frame)

            self.counter.classwise_counts["starttime"] = starttime
            self.counter.classwise_counts["endtime"] = datetime.now().isoformat()
            self.counter.classwise_counts["cameraid"] = self.config["camera_id"]

            success = self.send_post_request(self.counter.classwise_counts)
            if success:
                self.logger.info(f"Successfully sent data for video: {video_path}")
                self.logger.info(f"Classwise Counts: {self.counter.classwise_counts}")
            else:
                self.logger.warning(f"Failed to send data for video: {video_path}")
                self.logger.info(f"Classwise Counts: {self.counter.classwise_counts}")

            cap.release()
            return self.counter.classwise_counts

        except Exception as e:
            self.logger.error(f"Error processing video {video_path}: {e}")
            return None

    def send_post_request(self, json_body):
        """Sends object count data to the server."""
        headers = {'Content-Type': 'application/json'}
        try:
            response = requests.post(self.config["url"], json=json_body, headers=headers)
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Error sending POST request: {e}")
            return False

    def start(self):
        """Starts scanning for videos to process."""
        self.scan_and_process()

# if __name__ == "__main__":
#     print("PaintCam-process.py Process Started. Press Ctrl+C to Stop.")
#     video_processor = VideoProcessor()
#     video_processor.start()

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python Cam-process.py <camera_id>")
        print("Example: python Cam-process.py cam1")
        sys.exit(1)
    
    camera_id = sys.argv[1]
    print(f"PaintCam-process.py Process Started for {camera_id}. Press Ctrl+C to Stop.")
    video_processor = VideoProcessor(camera_id)
    video_processor.start()