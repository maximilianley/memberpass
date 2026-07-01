import threading
import ffmpeg
import subprocess
import os
import time
import shutil
import traceback

ffmpeg_exe_path = "C:\\Users\\maxim\\Documents\\programs\\ffmpeg\\ffmpeg-2024-05-27-git-01c7f68f7a-full_build\\ffmpeg-2024-05-27-git-01c7f68f7a-full_build\\bin\\"

def reformat_video(path, name, mime_type):

    def thread_execute():
        try:
            time.sleep(1)
            if os.path.exists(path + name + "." + mime_type):
                input_file_path = path
                output_file_path = path
                input_file_name = name + "." + mime_type
                temp_output_extension = "temp_out_"
                output_file_name = temp_output_extension + input_file_name

                # trim first
                trim_cmd = f'{ffmpeg_exe_path}ffmpeg.exe -i {input_file_path}{input_file_name} -ss 00:00:00 -to 00:00:05 -c:v copy {output_file_path}{output_file_name}'
                result = subprocess.run(trim_cmd, shell=True) # result if you wanna see the output of .run() .. or just set more parameters in .run() 
                # cancella e dai nuovo nome
                shutil.move(f'{output_file_path}{output_file_name}', f'{input_file_path}{input_file_name}')
                # os.remove(f'{output_file_path}{output_file_name}') # not necessary, .move() already deletes the old file 
                time.sleep(1)
                
                # reduce quality
                max_size_bytes = 900 * 1024 # un po meno di un 1MB
                if os.path.getsize(f'{input_file_path}{input_file_name}') > max_size_bytes:
                    comprime_cmd = f'{ffmpeg_exe_path}ffmpeg.exe -i {input_file_path}{input_file_name} -vcodec libx264 -crf 40 {output_file_path}{output_file_name}'
                    result = subprocess.run(comprime_cmd, shell=True)
                    time.sleep(0.5)
                    # cancella e dai nuovo nome
                    shutil.move(f'{output_file_path}{output_file_name}', f'{input_file_path}{input_file_name}')
                    # os.remove(f'{output_file_path}{output_file_name}')
                else:
                    #print("Video already small enough.")
                    1
            else:
                print("Given file doesnt exist it seems.")
        except Exception as e:
            traceback.print_exc()

    thread = threading.Thread(target = thread_execute)
    thread.start()
    
