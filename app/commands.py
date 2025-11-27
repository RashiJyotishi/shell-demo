import sys, os, shutil, subprocess


def echo(*arg):
    print(" ".join(arg))


def exit_shell():
    exit()

def type_command(arg):
    for i in range(len(arg)):
        if arg[i] in COMMANDS:
            print(arg[i] + " is a shell builtin")
        elif shutil.which(arg[i]) is not None:
            print(arg[i] + " is " + shutil.which(arg[i]))
        else:
            print(f"{arg[i]}: not found")

def run_ext(cmd,arg):
    path = shutil.which(cmd)

    if path is not None:
        subprocess.run([cmd]+arg, executable=path) #difference between[path]+arg and [cmd]+arg and using path separately as executable
    else:
        print(f"{cmd}: not found")

def pwd():
    working_dir = os.getcwd()
    print(working_dir)

def change_dir(arg):
    try:
        os.chdir(arg)
    except FileNotFoundError:
        print(f"cd: {arg}: No such file or directory")

COMMANDS = {
    "echo": echo,
    "exit": exit_shell,
    "type": type_command,
    "pwd": pwd,
    "cd": change_dir,
}