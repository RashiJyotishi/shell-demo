import sys
import shutil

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


COMMANDS = {
    "echo": echo,
    "exit": exit_shell,
    "type": type_command,
}