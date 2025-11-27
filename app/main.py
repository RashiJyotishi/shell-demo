import sys
# from commands import COMMANDS
from app import commands

def main():
    # TODO: Uncomment the code below to pass the first stage
    while True:
        sys.stdout.write("$ ")
        command = input()
        arg = command.strip().split(" ")
        input_str = arg[1:]
        if arg[0] == "exit":
            commands.exit_shell()
        elif arg[0] == "echo":
            commands.echo(*input_str)
        elif arg[0] =="type":
            commands.type_command(input_str)
        else:
            print(f"{command}: command not found")
        pass


if __name__ == "__main__":
    main()
