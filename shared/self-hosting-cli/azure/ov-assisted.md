`ov` creates nothing. It writes the files the commands use to `.openvidu/azure/`, in the stack's directory, and prints every command that creates the stack.

1. Review the commands, and run them from the stack's directory (`cd my-stack`) with your own credentials.
2. Finish with the command `ov` prints last, which carries the stack's name:

    ```bash
    ov stack deploy my-stack --cloud azure --mode assisted
    ```

    It finds the machines, waits for OpenVidu and registers the stack. It creates nothing.

!!! warning "Follow the commands as `ov` prints them"

    Assisted mode is guaranteed to work only when you run the commands `ov` prints, as it prints them. If you skip one, change one, or change the resources by hand, the stack is not guaranteed to work.
