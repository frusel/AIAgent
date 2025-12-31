import os
from google import genai
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):
    
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
        valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs

        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'
        
        directory_list = os.listdir(path=target_dir)

        output_list = []

        for item in directory_list:
            file_size = os.path.getsize(target_dir+"/"+item)
            is_dir = os.path.isdir(target_dir+"/"+item)
            output_list.append((f"- {item}: file_size={file_size} bytes, is_dir={is_dir}"))
        return "\n".join(output_list)
    
    except Exception as e:
        return f"Error: getting file info : {e}"

