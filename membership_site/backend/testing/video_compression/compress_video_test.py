# import ffmpeg
# video_path_description = "C:\\Users\\maxim\\Documents\\idee\\membership_site\\backend\\testing\\video_compression\\"

# Simplified version and explanation at: https://stackoverflow.com/a/64439347/12866353

# ffmpeg.input(video_path_description+"input_video.mp4").output(video_path_description+"output_video.wmv").run()

"""
import os
import subprocess

def compress_video(filename, folder_path):
    if filename.endswith('.mov') or filename.endswith('.mp4'):

        input_path = os.path.join(folder_path, filename)
        output_path = os.path.join(folder_path, f'compressed_{filename}' )

        ffmpeg_cmd = f'ffmpeg -i {input_path} -c:v libx264 -c:a copy -crf 20 {output_path}'
        subprocess.run(ffmpeg_cmd, shell=True)

folder_path = video_path_description
compress_video('input_video.mp4', folder_path)
"""

import ffmpeg
import subprocess

ffmpeg_exe_path = "C:\\Users\\maxim\\Documents\\programs\\ffmpeg\\ffmpeg-2024-05-27-git-01c7f68f7a-full_build\\ffmpeg-2024-05-27-git-01c7f68f7a-full_build\\bin\\"
input_file_path = "C:\\Users\\maxim\\Documents\\idee\\membership_site\\backend\\testing\\video_compression\\"
output_file_path = "C:\\Users\\maxim\\Documents\\idee\\membership_site\\backend\\testing\\video_compression\\"
input_file_name = "input_video.mp4"
output_file_name = "output_video.mp4"

ffmpeg_cmd = f'{ffmpeg_exe_path}ffmpeg.exe -i {input_file_path}{input_file_name} -vcodec libx264 -crf 40 {output_file_path}{output_file_name}'
# ffmpeg -i input.mp4 -ss 00:05:20 -t 00:10:00 -c:v copy -c:a copy output1.mp4 # ridurre durata video
# inquire about file size 
#subprocess.run(ffmpeg_cmd, shell=True)
#print("Executed shell command.")

import sys
sys.path.append("C:\\Users\\maxim\\Documents\\idee\\membership_site\\backend\\")
import video_formatter as vf
vf.reformat_video(input_file_path, "myvideo", "mp4")

"""
def compress_video(input_file, output_file, video_bitrate='1000k', audio_bitrate='128k', resolution=None):
    try:
        # Initialize the input
        input_stream = ffmpeg.input(input_file)
        
        # Initialize the output
        output_stream = ffmpeg.output(input_stream, output_file,
                                      video_bitrate=video_bitrate,
                                      audio_bitrate=audio_bitrate,
                                      vcodec='libx264',
                                      acodec='aac')

        # If resolution is specified, add it to the output settings
        if resolution:
            output_stream = output_stream.filter('scale', resolution[0], resolution[1])

        # Execute the ffmpeg command
        ffmpeg.run(output_stream, overwrite_output=True)
        print(f'Video has been compressed and saved as {output_file}')
    except ffmpeg.Error as e:
        print(f'An error occurred: {e}')
        print(e.stderr.decode())

"""

"""
def compress_video(input_file, output_file, video_bitrate='1000k', audio_bitrate='128k', resolution=None):
    try:
        # Initialize the input
        input_stream = ffmpeg.input(input_file)
        
        # Apply resolution filter if specified
        if resolution:
            input_stream = input_stream.filter('scale', resolution[0], resolution[1])
        
        # Initialize the output
        output_stream = ffmpeg.output(input_stream, output_file,
                                      video_bitrate=video_bitrate,
                                      audio_bitrate=audio_bitrate,
                                      vcodec='libx264',
                                      acodec='aac')
        
        # Execute the ffmpeg command
        ffmpeg.run(output_stream, overwrite_output=True)
        print(f'Video has been compressed and saved as {output_file}')
    except ffmpeg.Error as e:
        print(f'An error occurred: {e}')
        print(e.stderr.decode())


# Example usage
input_file = video_path + 'input_video.mp4'
output_file = video_path + 'output_video.mp4'
video_bitrate = '500k'  # Adjust the bitrate as needed for compression
audio_bitrate = '64k'   # Adjust the bitrate as needed for compression
resolution = (640, 480)  # Set to None if you don't want to change the resolution

compress_video(input_file, output_file, video_bitrate, audio_bitrate, resolution)

"""

