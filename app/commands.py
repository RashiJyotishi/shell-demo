from ast import arg
from shlex import join
import string
import sys, os, shutil, subprocess


def echo(arg):
    target = arg.strip("'").split("'")
    print(target)
    final_arg =""
    for i in range(len(target)):
        if target[i] !=" " and target[i] !="":
            final_arg+=target[i].strip("'")
    print(final_arg)
    # final = join(final_arg)
    # print(final.strip("'"))

def cat(arg):
    target = arg.strip("'").split("'")
    # print(target)
    final_arg =""
    for i in range(len(target)):
        if target[i] !=" " and target[i] !="":
            with open(target[i].strip("'"),'r') as f:
                final_arg+=f.read()
                final_arg+=" "
    print(final_arg)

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

def change_dir(input_str):
    target = input_str.strip()
    if target == "":
        home= os.environ.get("home")
        os.chdir(home)
        return os.chdir(home)

    if input_str.startswith("/") :
        if os.path.isdir(target):
            os.chdir(target)
            return os.chdir(target)
        else:
            print(f"cd: {input_str}: No such file or directory")
        return
    elif input_str.startswith("~"):
        target = os.path.expanduser(input_str)
        if os.path.isdir(target):
            os.chdir(target)
            return os.chdir(target)
        else:
            print(f"cd: {input_str}: No such file or directory")
        return

    arg = input_str.strip().split("/")
    path = os.getcwd()
    path_list = path.split("/")

    for i in range(len(arg)):
        if arg[i]=="." or arg[i]=="" :
            pass
        elif arg[i] =="..":
            path_list.pop()
            new_path ="/".join(path_list)
            os.chdir(new_path)
        elif os.path.isdir(arg[i]):
            path_list.append(arg[i])
            new_path ="/".join(path_list)
            os.chdir(new_path)
        else:
            print(f"cd: {input_str}: No such file or directory")

COMMANDS = {
    "echo": echo,
    "exit": exit_shell,
    "type": type_command,
    "pwd": pwd,
    "cd": change_dir,
    "cat": cat,
}