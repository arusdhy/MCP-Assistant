
#temporary testing file
from file_tools import (
    list_files,
    search_files,
    read_file,
    search_file_contents
)

print("\n--- LIST FILES ---")
print(list_files(""))

print("\n--- SEARCH FILES ---")
print(search_files("python"))

print("\n--- READ FILE ---")
print(read_file("Projects/python_project.txt"))

print("\n--- SEARCH CONTENTS ---")
print(search_file_contents("machine learning"))
