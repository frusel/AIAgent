import os
import subprocess
from google import genai
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs the specified python file in a specified directory relative to the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to run, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="A single argument to run the file with"
                ),
                description="Optional List of arguments to run the file with, default is None",
            ),
        },
        required=["file_path"]
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        working_dir_abs = os.path.abspath(working_directory)
        abs_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
        valid_abs_file_path = os.path.commonpath([working_dir_abs, abs_file_path]) == working_dir_abs

        if not valid_abs_file_path:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(abs_file_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", abs_file_path]
       
        if args != None:
            command.extend(args)
        
        completed_process = subprocess.run(command, capture_output=True, timeout = 30, text=True, cwd = working_dir_abs)
        
        output_string = ""

        if completed_process.returncode != 0:
            output_string = f"Process exited with code {completed_process.returncode}\n"
        if completed_process.stdout.strip() == "" and completed_process.stderr.strip() == "":
            output_string = f"{output_string}No output produced"
        else:
            output_string = f"{output_string}STDOUT: {completed_process.stdout}\nSTDERR:{completed_process.stderr}"
        
        print(repr(output_string))

        return output_string            

    except Exception as e:
        return f"Error: executing Python file: {e}"