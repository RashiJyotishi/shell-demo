import sys


def main():
    # TODO: Uncomment the code below to pass the first stage
    while True:
        sys.stdout.write("$ ")
        command = input()
        if command == "exit":
            break
        arg = command.split(" ")[0]
        if arg == "echo":
            input_str = command.split(" ")[1:]
            print(" ".join(input_str))
        else:
            print(f"{command}: command not found")
        pass


if __name__ == "__main__":
    main()
