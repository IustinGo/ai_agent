import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=None):

	try:
		abs_working_dir = os.path.abspath(working_directory)
		abs_file_path = os.path.normpath(os.path.join(abs_working_dir, file_path))

		if os.path.commonpath([abs_working_dir, abs_file_path]) != abs_working_dir:
			return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
		if os.path.isfile(abs_file_path) == False:
			return f'Error: "{file_path}" does not exist or is not a regular file'
		if not file_path.endswith(".py"):
			return f'Error: "{file_path}" is not a Python file'

		command = ["python", abs_file_path]
		if not args == None:
			command.extend(args)

		result = subprocess.run(command, cwd=abs_working_dir, capture_output=True, text=True, timeout=30)
		string = []
		if result.returncode != 0:
			string.append(f"Process exited with code {result.returncode}")
		if not result.stdout and not result.stderr:
			string.append("No output produced")
		else:
			if result.stdout:
				string.append(f"STDOUT: {result.stdout}")
			if result.stderr:
				string.append(f"STDERR: {result.stderr}")
		return "\n".join(string)

	except Exception as e:
		return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file with optional command-line arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to the file which should be run",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                ),
                description="Arguments given by the user to run the function",
            ),
        },
    required=["file_path"]
    ),
)
