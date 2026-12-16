1. `ov` writes the rendered template and its variables to `.openvidu/digitalocean/` and prints the commands that create the stack, without running them.
2. Review the commands and run them yourself, with your own credentials.
3. Finish with the command `ov` printed last, which carries the name of the stack:

    ```bash
    ov stack deploy openvidu --cloud digitalocean --mode assisted
    ```

    It waits for OpenVidu and registers the stack. It creates nothing.
