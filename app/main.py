import os, sys, shlex, readline
# from commands import COMMANDS
from . import commands

readline.set_completer(commands.complete)
readline.parse_and_bind("tab: complete")
readline.parse_and_bind("set bell-style audible")
readline.set_history_length(1000)
readline.parse_and_bind('"\\e[A": history-search-backward')
readline.parse_and_bind('"\\e[B": history-search-forward')

def main():
    # TODO: Uncomment the code below to pass the first stage
    history_list = []
    # Load history from HISTFILE on startup (if set)
    histfile = os.environ.get('HISTFILE')
    if histfile is not None and os.path.exists(histfile):
        with open(histfile,'r') as f:
            for line in f:
                history_list.append(line.strip())


    while True:
        # print(os.environ['HISTFILE'])
        # sys.stdout.write("$ ")
        command = input("$ ")
        arg = shlex.split(command)
        # print(arg)
        history_list.append(command)
        cmd_name = arg[0]
        input_str = arg[1:]
        if cmd_name == "exit":
            # commands.history_write(history_list, file=None)
            commands.exit_shell(history_list)
        elif len(arg)>3 and (arg[-2] == '>' or arg[-2]=='1>'):
            commands.redirect_output(cmd_name,arg[1:-2],arg[-1])
        elif len(arg)>3 and (arg[-2] == '>>' or arg[-2]=='1>>'):
            commands.append_output(cmd_name,arg[1:-2],arg[-1])
        elif len(arg)>3 and (arg[-2] == '2>' ):
            commands.redirect_err(cmd_name,arg[1:-2],arg[-1])
        elif len(arg)>3 and (arg[-2] == '2>>' ):
            commands.append_err(cmd_name,arg[1:-2],arg[-1])
        elif'|' in arg:
            commands.pipeline(arg)
        elif cmd_name == "echo":
            commands.echo(input_str)

        elif cmd_name == "history":
            if command == "history":
                commands.history(history_list)
            elif arg[1] == "-r":
                if len(arg)==2:
                    commands.history_read(history_list, file=None)
                else:
                    commands.history_read(history_list, file=str(arg[-1]))
            elif arg[1] == "-w":
                if len(arg)==2:
                    commands.history_write(history_list, file=None)
                else:
                    commands.history_write(history_list, file=str(arg[-1]))
            elif arg[1] == "-a":
                if len(arg)==2:
                    commands.history_append(history_list, file=None)
                else:
                    commands.history_append(history_list, file=str(arg[-1]))


            elif len(arg)==2:
                commands.history_limit(history_list,int(arg[1]))

        elif cmd_name =="type":
            commands.type_command(input_str)
        elif cmd_name =="pwd":
            commands.pwd()
        elif cmd_name =="cd":
            commands.change_dir(input_str[0])
        elif cmd_name =="cat":
            commands.cat(input_str)
        elif command.startswith('"')or command.startswith("'"):
            arg2=shlex.split(command)
            cmd_name=arg2[0]
            argg=arg2[1:]
            commands.quoted_executable(cmd_name,argg)
        else:
            commands.run_ext(cmd_name, input_str)
            # print(f"{command}: command not found")



if __name__ == "__main__":
    main()
