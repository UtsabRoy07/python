import cv2
import os

def video_to_images(video_path, output_folder, frames_per_minute):
    # Check if the video file exists
    if not os.path.exists(video_path):
        print(f"Error: Video file '{video_path}' not found.")
        return

    # Create the output folder if it doesn't exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
        print(f"Created output folder: '{output_folder}'")

    # Open the video file
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print(f"Error: Could not open video file '{video_path}'. Please check if the file is corrupted or in an unsupported format.")
        return

    # Get video properties
    native_fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    if native_fps == 0 or total_frames == 0:
        print("Error: Could not determine video properties. The video might be invalid.")
        return

    duration_seconds = total_frames / native_fps
    
    print("\n--- Video Details ---")
    print(f"Native FPS: {native_fps:.2f}")
    print(f"Total Frames: {total_frames}")
    print(f"Duration: {duration_seconds:.2f} seconds ({duration_seconds/60:.2f} minutes)")

    # Calculate how many frames to skip to achieve the desired frames_per_minute
    frames_per_second_to_extract = frames_per_minute / 60.0
    
    if frames_per_second_to_extract > native_fps:
        print(f"\nWarning: Requested rate ({frames_per_minute} FPM) is higher than the video's native frame rate ({native_fps*60:.0f} FPM).")
        print("Extracting all available native frames instead.")
        frame_interval = 1
    else:
        frame_interval = int(round(native_fps / frames_per_second_to_extract))

    print(f"\nExtracting 1 frame every {frame_interval} native frames...")

    current_frame = 0
    extracted_count = 0

    # Instead of reading every frame sequentially, we jump directly to the frames we need.
    # This prevents decoding errors on intermediate frames and is much faster.
    while current_frame < total_frames:
        # Jump directly to the desired frame
        cap.set(cv2.CAP_PROP_POS_FRAMES, current_frame)
        ret, frame = cap.read()
        
        if ret:
            # Format the filename with leading zeros (e.g., image_00001.jpg)
            output_file = os.path.join(output_folder, f"image_{extracted_count:05d}.jpg")
            
            # Save the image
            cv2.imwrite(output_file, frame)
            extracted_count += 1
            
            # Print a progress update occasionally
            if extracted_count % 10 == 0:
                print(f"Extracted {extracted_count} images...")
        else:
            # If we hit an unrecoverable corrupted frame at exactly this position, skip to next
            pass

        # Advance exactly by the calculated interval
        current_frame += frame_interval

    # Release the video capture object
    cap.release()
    print(f"\nDone! Successfully extracted {extracted_count} images to the '{output_folder}' folder.")

if __name__ == "__main__":
    print("========================================")
    print("      Video to Images Converter         ")
    print("========================================\n")
    
    # Get inputs from the user
    video_path = input("1. Enter the path to the video file (e.g., my_video.mp4): ").strip()
    
    # Clean up the path if the user drag-and-dropped the file into the terminal (removes surrounding quotes)
    if video_path.startswith('"') and video_path.endswith('"'):
        video_path = video_path[1:-1]
    elif video_path.startswith("'") and video_path.endswith("'"):
        video_path = video_path[1:-1]
    
    output_folder = input("2. Enter the name of the folder to save images (default: 'output_images'): ").strip()
    if not output_folder:
        output_folder = "output_images"
        
    fpm_input = input("3. How many frames do you want to extract per minute of video? (e.g., 60 for 1 image per second): ").strip()
    
    try:
        frames_per_minute = float(fpm_input)
        if frames_per_minute <= 0:
            print("Error: Please enter a positive number for frames per minute.")
        else:
            # Run the conversion
            video_to_images(video_path, output_folder, frames_per_minute)
    except ValueError:
        print("Error: Invalid input for frames per minute. Please enter a valid number.")
