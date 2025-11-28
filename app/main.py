import cmd
import sys, shlex
# from commands import COMMANDS
from . import commands

def main():
    # TODO: Uncomment the code below to pass the first stage
    while True:
        sys.stdout.write("$ ")
        command = input()
        arg = shlex.split(command)
        # print(arg)
        cmd = arg[0]
        input_str = arg[1:]
        if cmd == "exit":
            commands.exit_shell()
        elif len(arg)>3 and (arg[-2] == '>' or arg[-2]=='1>'):
            commands.redirect_output(cmd,arg[1:-2],arg[-1])
        elif len(arg)>3 and (arg[-2] == '>>' or arg[-2]=='1>>'):
            commands.append_output(cmd,arg[1:-2],arg[-1])
        elif len(arg)>3 and (arg[-2] == '2>' ):
            commands.redirect_err(cmd,arg[1:-2],arg[-1])
        elif len(arg)>3 and (arg[-2] == '2>>' ):
            commands.append_err(cmd,arg[1:-2],arg[-1])
        elif cmd == "echo":
            commands.echo(input_str)
        elif cmd =="type":
            commands.type_command(input_str)
        elif cmd =="pwd":
            commands.pwd()
        elif cmd =="cd":
            commands.change_dir(input_str[0])
        elif cmd =="cat":
            commands.cat(input_str)
        elif command.startswith('"')or command.startswith("'"):
            arg2=shlex.split(command)
            cmd=arg2[0]
            argg=arg2[1:]
            commands.quoted_executable(cmd,argg)
        else:
            commands.run_ext(cmd, input_str)
            # print(f"{command}: command not found")


if __name__ == "__main__":
    main()
