import pyrealsense2 as rs
import os
import sys
import glob

def list_bag_files():
   """Find all .bag files in current directory"""
   bag_files = glob.glob("*.bag")
   return sorted(bag_files)

def extract_point_clouds(bag_file, frame_interval=2):
   """Extract point clouds from .bag file"""
   
   if not os.path.exists(bag_file):
       print(f"File {bag_file} does not exist!")
       return False
   
   print(f"\nProcessing {bag_file}...")
   print(f"Saving every {frame_interval}. frame")
   print("Press Ctrl+C to interrupt\n")
   
   # Setup pipeline
   pipeline = rs.pipeline()
   config = rs.config()
   config.enable_device_from_file(bag_file)
   
   try:
       pipeline.start(config)
       pc = rs.pointcloud()
       frame_num = 0
       saved_count = 0
       
       while True:
           frames = pipeline.wait_for_frames()
           depth = frames.get_depth_frame()
           color = frames.get_color_frame()
           
           if not depth:
               continue
           
           points = pc.calculate(depth)
           pc.map_to(color)
           
           # Save point cloud according to interval
           if frame_num % frame_interval == 0:
               filename = f"frame_{frame_num:04d}.ply"
               points.export_to_ply(filename, color)
               saved_count += 1
               print(f"✓ Saved: {filename}")
           
           frame_num += 1
           
   except KeyboardInterrupt:
       print(f"\n\nUser interrupted processing")
       print(f"Processed frames: {frame_num}")
       print(f"Saved PLY files: {saved_count}")
       return True
       
   except Exception as e:
       print(f"\nReached end of .bag file! Reason: {e}")
       print(f"Total processed frames: {frame_num}")
       print(f"Saved PLY files: {saved_count}")
       return True
       
   finally:
       pipeline.stop()

def main():
   """Main function"""
   
   # Check command line arguments
   if len(sys.argv) < 2:
       print("RealSense .bag to PLY Point Cloud Extractor")
       print("=" * 50)
       print("Missing .bag file argument!")
       print(f"\nUsage: python {sys.argv[0]} <bag_filename> [interval]")
       print("\nExamples:")
       print(f"  python {sys.argv[0]} recording.bag")
       print(f"  python {sys.argv[0]} recording.bag 3")
       
       # Show available .bag files
       bag_files = list_bag_files()
       if bag_files:
           print(f"\nAvailable .bag files in directory:")
           for bag_file in bag_files:
               print(f"  - {bag_file}")
       
       return
   
   # Get arguments
   bag_file = sys.argv[1]
   
   # Interval (optional, default = 2)
   frame_interval = 30
   if len(sys.argv) >= 3:
       try:
           frame_interval = int(sys.argv[2])
           if frame_interval < 1:
               print("Interval must be a positive number!")
               return
       except ValueError:
           print("Interval must be a number!")
           return
   
   # Extract point clouds
   success = extract_point_clouds(bag_file, frame_interval)
   
   if success:
       print(f"\nFINISHED! PLY files have been saved to current directory.")
       print(f"You can use them for multiway registration.")

if __name__ == "__main__":
   main()