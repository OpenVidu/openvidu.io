`ov` prints every command that creates the stack, and runs none of them. The template they apply is in `my-stack/.openvidu/digitalocean/`, for you to review.

1. Run the commands yourself, with your own credentials, from the stack's directory (`cd my-stack`).
2. Finish with the command `ov` printed last, which carries the name of the stack:

    ```bash
    ov stack deploy my-stack --cloud digitalocean --mode assisted
    ```

    It finds the machines, waits for OpenVidu and registers the stack. It creates nothing.

!!! warning "Follow the commands `ov` prints"

    Assisted mode is guaranteed to work only when you run the commands as `ov` prints them. If you skip or change any of them, or change the resources by hand, the deploy may not work.
