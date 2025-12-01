import io
import sys, os, shutil, subprocess, readline

_last_prefix = None
_last_matches = None
lst_written_idx = 0

def echo(arg):
    ans= ""
    for it in arg:
        ans+= it+" "
    ans=ans.rstrip(' ')
    print(ans)


def redirect_output(cmd_name, arg, filename):
    path = find_exe(cmd_name)
    # print("redirect")
    if path is None:
        print(f"{cmd_name}: not found")
        return

    with open(filename,'w') as f:
        subprocess.run([path, *arg], stdout=f)
        #stdout=f ---> redirecting output to file

# stdout=subprocess.PIPE → capture the program’s output
# stderr=subprocess.PIPE → capture the program’s error messages
# stdin=subprocess.PIPE → pass data into the program manually

def redirect_err(cmd_name, arg, filename):
    path = find_exe(cmd_name)
    # print("redirect err")
    if path is None:
        print(f"{cmd_name}: not found")
        return
    # ans =""
    with open(filename,'w') as f:
        subprocess.run([path, *arg], stderr=f)
        #stdout=subprocess.PIPE --- Do NOT print the command’s output to the screen.
        #Capture it in a variable so I can read it
        #stderr=f ---> redirecting error to file

def append_output(cmd_name, arg, filename):
    path = find_exe(cmd_name)
    # print("append_output")
    if path is None:
        print(f"{cmd_name}: not found")
        return

    with open(filename,'a') as f:
        subprocess.run([path, *arg], stdout=f)

def append_err(cmd_name, arg, filename):
    path = find_exe(cmd_name)
    # print("append_err")
    if path is None:
        print(f"{cmd_name}: not found")
        return

    with open(filename,'a') as f:
        subprocess.run([path, *arg], stderr=f)

def cat(arg):
    final_arg =""
    for t in arg:
        with open(t,'r') as f:
            # final_arg+=(f.read()).rstrip('\n') # f.read() returns that including the newline \n.
            sys.stdout.write(f.read())
        # final_arg = final_arg.rstrip('\n')
    # print(final_arg)

def exit_shell(history_list):
    history_append(history_list, file=None)
    sys.exit(0)

def run_builtin(cmd):
    #cmd is list like ['echo', 'hello', 'world'] -> returns bytes.
    buffer = io.StringIO()
    old_stdout = sys.stdout
    sys.stdout = buffer
    try:
        COMMANDS[cmd[0]](cmd[1:])   # run builtin with args
    finally:
        sys.stdout = old_stdout

    return buffer.getvalue().encode()

def run_external(cmd, prev_out=None):
    #cmd is list like ['wc'], 'input_bytes' may be None or bytes.
    path = shutil.which(cmd[0])
    if path is None:
        print(f"{cmd[0]}: command not found")
        return b""

    proc = subprocess.run(   # Run the external command and for buffered and sequential pipeline
        [path, *cmd[1:]],
        input=prev_out,
        stdout=subprocess.PIPE, # including this line means --> capturing the output instead of printing it in terminal
        stderr=subprocess.PIPE #including this line means --> not letting the error to print in terminal
    )
    return proc.stdout

# def next_builtin_pipeline(arg2):
#     buffer = io.StringIO() # now buffer is like a small container(object) that can hold text.
#     old_stdout = sys.stdout # saving the current sys.stdout so that we can restore it later
#     sys.stdout = buffer # redirecting sys.stdout to buffer
#     try:
#         COMMANDS[arg2[0]](arg2[1:]) # running the left command which is builtin
#     finally:
#         sys.stdout = old_stdout # restoring the original sys.stdout
#         # print("buffer = ", repr(buffer.getvalue()))

#     output = buffer.getvalue().encode()
#     return output

# def next_external_pipeline(prev_out, arg1, arg2):

#     path = shutil.which(arg2[0])

#     proc = subprocess.Popen([path, *arg2[1:]], stdin=subprocess.PIPE)
#     proc.communicate(input=prev_out) # communicate() sends data to stdin and reads data
#     return proc.stdout

def split_pipeline(args):
    i=0
    arguments = [[]]
    for it in args:
        if it=='|':
            i+=1
            arguments.append([])
        else:
            arguments[i].append(it)
    # print(arguments)
    return arguments

def pipeline(args):
    # print(args)
    arguments = split_pipeline(args)

    if all( cmd[0] not in COMMANDS for cmd in arguments):  # If all commands are external so run a chain of Popen
        processes = []    # chain of processes
        prev_proc = None

        # enumerate() gives both the index and the value of each element simultaneously

        for i, cmd in enumerate(arguments):
            path = shutil.which(cmd[0])

            if path is None:
                print(f"{cmd[0]}: command not found")
                return
            if i == 0:
                p = subprocess.Popen([path, *cmd[1:]], stdout=subprocess.PIPE)
                # print("process 1")
            elif i < len(arguments) - 1:
                p = subprocess.Popen([path, *cmd[1:]],
                                     stdin =prev_proc.stdout,
                                     stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE)
                # print("process 2")
            else:
                p = subprocess.Popen([path, *cmd[1:]],
                                     stdin=prev_proc.stdout)
                # prev_proc.stdout.close()
                # print("last process")
            # coz we have used the stdout of previous process .. we will close it
            if prev_proc:
                prev_proc.stdout.close()
                # print("output closed")

            processes.append(p)
            prev_proc = p

        # processes[-1].communicat() gives firstly the stdout and then the stderr so
        # out, err = processes[-1].communicate()
        # sys.stdout.buffer.write(out)
        # sys.stderr.buffer.write(err)

        for p in processes: #wait for earlier procs in case they are not complete
            # print("process completed")
            p.wait()


    else: # for buffered and sequential pipeline where run_builtin + run_external
        i=1
        prev_out = None
        if arguments[0][0] in COMMANDS:
            prev_out = run_builtin(arguments[0])
        elif shutil.which(arguments[0][0]) is not None:
            prev_out = run_external(arguments[0])
        else:
            print(f"{arguments[0][0]}: not found")
            return

        while i < len(arguments):
            previous = arguments[i-1]
            current = arguments[i]
            # prev_builtin = previous in COMMANDS
            curr_builtin = current[0] in COMMANDS
            # prev_path = shutil.which(previous[0])
            curr_path = shutil.which(current[0])
            if curr_builtin:
                prev_out = run_builtin(current)
            elif not curr_builtin and curr_path:
                prev_out = run_external(current, prev_out)
            else:
                prev_out = None
            i+=1

        if prev_out is not None:
            sys.stdout.buffer.write(prev_out) # write raw bytes, like a real shell
            return
        else:
            print("any one of the commands in pipeline not found")

    # arg1 = args[0:pipe_index]
    # arg2 = args[pipe_index+1:]
    # path1 = shutil.which(arg1[0])
    # path2 = shutil.which(arg2[0])

    # left_cmd_builtin = arg1[0] in COMMANDS
    # right_cmd_builtin = arg2[0] in COMMANDS

    # # external | builtin
    # if right_cmd_builtin: # if right one is builtin then ignore the left one and just run right one
    #     if path1 is None:
    #         print(f"{arg2[0]}: not found")
    #         return
    #     try:
    #         devnull = open(os.devnull, "w") #/dev/null on unix systems --> Anything you write to this file is immediately discarded.
    #         old_stdout = sys.stdout
    #         sys.stdout = devnull #redirecting stdout to devnull
    #     finally:
    #         sys.stdout = old_stdout
    #         devnull.close()
    #     subprocess.run(arg1, stdout=subprocess.DEVNULL, stderr = subprocess.DEVNULL, executable=path1)
    #     COMMANDS[arg2[0]](arg2[1:])
    #     return

    # # builtin | external
    # if left_cmd_builtin and not right_cmd_builtin:
        # buffer = io.StringIO() # now buffer is like a small container(object) that can hold text.
        # old_stdout = sys.stdout # saving the current sys.stdout so that we can restore it later
        # sys.stdout = buffer # redirecting sys.stdout to buffer
        # try:
        #     COMMANDS[arg1[0]](arg1[1:]) # running the left command which is builtin
        # finally:
        #     sys.stdout = old_stdout # restoring the original sys.stdout
        #     # print("buffer = ", repr(buffer.getvalue()))

        # output = buffer.getvalue().encode()

    #     proc = subprocess.Popen([path2, *arg2[1:]], stdin=subprocess.PIPE)
    #     proc.communicate(input=output) # communicate() sends data to stdin and reads data
    #     return

    # # external | external
    # if not left_cmd_builtin and not right_cmd_builtin:
    #     if path1 is None:
    #         print(f"{arg1[0]}: not found")
    #         return
    #     if path2 is None:
    #         print(f"{arg2[0]}: not found")
    #         return
    #     # Create a pipe
        # r, w = os.pipe()
        # # print("p3")
        # # First process writes into w
        # p1 = subprocess.Popen([path1, *arg1[1:]], stdout=w) #Popen = process open
        # # print("p1")
        # # Second process reads from r
        # p2 = subprocess.Popen([path2, *arg2[1:]], stdin=r)
        # # print("p2")

        # os.close(r) # Close unused ends of the pipe in the parent process
        # os.close(w)

        # p1.wait() #wait for process to complete
        # p2.wait()



    # if arg1[0] in COMMANDS:
    #     try:
    #         devnull = open(os.devnull, w) #/dev/null on unix systems --> Anything you write to this file is immediately discarded.
    #         old_stdout = sys.stdout
    #         sys.stdout = devnull #redirecting stdout to devnull
    #     finally:
    #         sys.stdout = old_stdout
    #         devnull.close()
    #     if arg2[0] in COMMANDS:
    #         pass

    # # builtin | builtin
    # if arg1[0] in COMMANDS and arg2[0] in COMMANDS:
    #     COMMANDS[arg1[0]](arg1[0], arg1[1:])
    #     COMMANDS[arg2[0]](arg2[0], arg2[1:])
    #     return

def type_command(arg):
    for i in range(len(arg)):
        if arg[i] in COMMANDS:
            print(arg[i] + " is a shell builtin")
        elif shutil.which(arg[i]) is not None:
            print(arg[i] + " is " + shutil.which(arg[i]))
        else:
            print(f"{arg[i]}: not found")

def find_exe(exe):  # This does exactly the same as shutil.which()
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

def run_ext(cmd_name,arg):
    path = shutil.which(cmd_name)
    if cmd_name == "" or cmd_name is None:
        return
    elif path is not None:
        subprocess.run([cmd_name]+arg, executable=path)
        #difference between[path]+arg and [cmd]+arg and using path separately as executable
    else:
        print(f"{cmd_name}: not found")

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

def history(history_list):
    i=0
    for i, hist in enumerate(history_list):
        print("    "+str(i+1)+" "+hist)
        i+=1
    return

def history_limit(history_list,n):
    i=len(history_list)-n
    for i in range(i, len(history_list)):
        print("    "+str(i+1)+"  "+history_list[i])
    return

# def history_search_backward(prefix, history_list):
#     for cmd in reversed(history_list):
#         if cmd.startswith(prefix):
#             return "$ " + cmd
#     return None

# def history_search_forward(prefix, history_list):
#     for cmd in history_list:
#         if cmd.startswith(prefix):
#             return cmd
#     return None

def history_read(history_list, file):
    global lst_written_idx
    if file is None:
        file = os.environ.get("HISTFILE")

    with open(file,'r') as f:
        for line in f:
            history_list.append(line.rstrip('\n'))

    lst_written_idx = len(history_list)
    return

def history_write(history_list, file):
    global lst_written_idx
    if file is None:
        file = os.environ.get("HISTFILE")

    if not file:
        lst_written_idx = len(history_list)
        return

    with open(os.path.expanduser(file),'w') as f:
        for line in history_list:
            f.write(line+'\n')

    lst_written_idx = len(history_list)
    return

def history_append(history_list, file):
    global lst_written_idx
    if file is None:
        file = os.environ.get("HISTFILE")
        if file is None:
            lst_written_idx = len(history_list)
            return

    with open(os.path.expanduser(file),'a') as f:
        for line in history_list[lst_written_idx:]:
            f.write(line+'\n')
    lst_written_idx = len(history_list)
    return

COMMANDS = {
    "echo": echo,
    "exit": exit_shell,
    "type": type_command,
    "pwd": pwd,
    "cd": change_dir,
    "history": history,
}

def all_command_names():
    names = set(COMMANDS.keys())

    paths = os.environ.get("PATH","")
    #Give me the PATH environment variable.
    #If PATH is missing, return an empty string instead of throwing an error.
    for directory in paths.split(os.pathsep):
        try:
            for filename in os.listdir(directory):
                full = os.path.join(directory,filename)
                if os.path.isfile(full) and os.access(full, os.X_OK):
                    names.add(filename)
        except FileNotFoundError:
            continue

    return sorted(names)

command_names = all_command_names()

def longest_common_prefix(strs):
    if not str:
        return ""

    prefix = strs[0]
    for s in strs:
        i=0
        while i<len(prefix) and i<len(s) and prefix[i]==s[i]:
            i+=1
        prefix = prefix[:i]
        if not prefix:
            break
    return prefix

def complete(text, state):
    # state = 0
    global _last_prefix, _last_matches # use the global one to track last tab state

    buffer = readline.get_line_buffer()
    begin = readline.get_begidx()
    # names =COMMANDS.keys()
    # print(buffer)
    # print(begin)
    # begidx is the index of starting of first letter of argument after command
    # print(command_names)

    if begin != 0:  # Only autocomplete first token → builtin command
        return None
    if state != 0:  # We only want to react once per TAB press: state == 0
        return None

    matches = [s for s in command_names if s.startswith(text)]

    if len(matches)==0:
        # print("NO MATCH BRANCH", file=sys.stderr)  # debug
        sys.stdout.write('\a')
        sys.stdout.flush()
        _last_prefix = None
        _last_matches = None
        return None

    elif len(matches) == 1:
        # print("ONE MATCH BRANCH", file=sys.stderr)  # debug
        ans = matches[0] + " "
        _last_prefix = None
        _last_matches = None
        return ans

#below one is important so dont delete it
    # if len(matches) > 1:
        # beep it

    if len(matches)>1:
        if(text==matches[0]):
            matches[0]=matches[0]+" "
            return matches[0]
        lcp = longest_common_prefix(matches)
        # print("LCP:", lcp, file=sys.stderr)
        # if len(lcp) > len(text):
        if len(lcp) > len(text) and len(lcp)==len(matches[0]):
            return lcp
        else:
            sys.stdout.write('\a')
            sys.stdout.flush()
        _last_prefix = text
        _last_matches = matches
        sys.stdout.write("\n")
        sys.stdout.write("  ".join(matches))
        sys.stdout.write("\n")

        sys.stdout.write("$ "+buffer)
        sys.stdout.flush()
        return None
        # print(matches)
        # return matches[0]+" "

    if _last_prefix != text or _last_matches!=matches: #on first tab do this
        # print("FIRST TAB MULTI MATCH BRANCH", file=sys.stderr)
        # print("BELL REPR:", repr('\a'), file=sys.stderr)
        sys.stdout.write('\a')
        sys.stdout.flush()
        _last_prefix = text
        _last_matches = matches
        return None

    # on second tab do this
    # print("SECOND TAB MULTI MATCH BRANCH", file=sys.stderr)
    sys.stdout.write("\n")
    sys.stdout.write("  ".join(matches))
    sys.stdout.write("\n")

    sys.stdout.write("$ "+buffer)
    sys.stdout.flush()

    # now reset it
    _last_matches = None
    _last_prefix = None
    return