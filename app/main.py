import cmd
import sys
# from commands import COMMANDS
from . import commands

def main():
    # TODO: Uncomment the code below to pass the first stage
    while True:
        sys.stdout.write("$ ")
        command = input()
        arg = command.strip().split(" ")
        cmd = arg[0]
        input_str = arg[1:]
        if cmd == "exit":
            commands.exit_shell()
        elif cmd == "echo":
            commands.echo(*input_str)
        elif cmd =="type":
            commands.type_command(input_str)
        elif cmd =="pwd":
            commands.pwd()
        elif cmd =="cd":
            commands.change_dir(input_str[0])
        else:
            commands.run_ext(cmd, input_str)
            # print(f"{command}: command not found")
        pass


if __name__ == "__main__":
    main()
