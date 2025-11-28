# from ast import arg
# from shlex import join
# import string
import sys, os, shutil, subprocess, shlex


def echo(arg: str):
    target = shlex.split(arg)
    # print(target)
    ans= ""
    for it in target:
        ans+= it + " "
    print(ans.strip())
    # print(" ".join(target))
    # chk = 1 # 1 means outside quotes, 0 means inside quotes
    # ans_chars = []

    # for char in arg:
    #     ck =1
    #     if char != " " and char != "'":
    #         ans_chars.append(char)
    #         ck=1
    #     elif char == " " and chk == 1 and ck == 1:
    #         ans_chars.append(char)
    #         ck =1-ck
    #     elif char == " " and chk == 0:
    #         ans_chars.append(char)
    #         # ck =1-ck
    #     elif char == "'":
    #         chk = 1 - chk

    # ans = "".join(ans_chars)
    # print(ans)
    # final_arg =""
    # for i in range(len(target)):
    #     if target[i] !=" " and target[i] !="":
    #         final_arg+=target[i].strip("'")
    # print(final_arg)

def redirect_output(cmd, arg, filename):
    path = find_exe(cmd)
    # print("redirect")
    if path is None:
        print(f"{cmd}: not found")
        return

    with open(filename,'w') as f:
        subprocess.run([path, *arg], stdout=f)
        #stdout=f ---> redirecting output to file

def redirect_err(cmd, arg, filename):
    path = find_exe(cmd)
    # print("redirect err")
    if path is None:
        print(f"{cmd}: not found")
        return
    # ans =""
    with open(filename,'w') as f:
        subprocess.run([path, *arg], stderr=f)
        #stdout=subprocess.PIPE --- Do NOT print the command’s output to the screen.
        #Capture it in a variable so I can read it
        #stderr=f ---> redirecting error to file


def cat(arg):
    target = shlex.split(arg)
    # print(target)
    final_arg =""
    for t in target:
        if t.startswith('"') and t.endswith('"'):
            t = t.strip('"')
        elif t.startswith("'") and t.endswith("'"):
            t = t.strip("'")
        # t = t.replace("'","")
        # print(t)
        # if target[i] !=" " and target[i] !="":
            # clean_path = target[i].strip('"').replace("'","")
        with open(t,'r') as f:
            final_arg+=f.read()
            # print(final_arg)
        final_arg = final_arg.rstrip('\n')
        final_arg = final_arg.strip("'")
    print(final_arg.strip('"'))

# def parse_input(arg: str):
#     length = len(arg)
#     in_double = False
#     in_single = False
#     current = ""
#     result = []

#     for i in range(length):
#         if arg[i] =='"':
#             in_double = not in_double
#             else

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

def find_exe(exe):
    for dict in os.environ["PATH"].split(":"):
        path = os.path.join(dict, exe)
        if os.path.isfile(path) and os.access(path, os.X_OK):
            #to check if path is valid or not and then check whether we have the proper permission to access and execute it
            return path

    return None

def quoted_executable(exe, arg: list[str]):
    path = find_exe(exe)

    if path is not None:
        # ans = ""
        # for argument in arg:
        subprocess.run([path, *arg]) #running that path for all the attached arguments
        #     with open(path+argument, 'r') as f:
        #         ans+= f.read()
        # ans.rstrip('\n')
        #difference between[path]+arg and [cmd]+arg and using path separately as executable
        # print(ans)
    else:
        print(f"{exe}: not found")

def run_ext(cmd,arg):
    path = shutil.which(cmd)
    if cmd == "" or cmd is None:
        return
    elif path is not None:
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
            return "stderr"
    elif input_str.startswith("~"):
        target = os.path.expanduser(input_str)
        if os.path.isdir(target):
            os.chdir(target)
            return os.chdir(target)
        else:
            print(f"cd: {input_str}: No such file or directory")
            return "stderr"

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
}