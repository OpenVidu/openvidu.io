??? info "Advanced: the range of the VPC"

    By default each stack gets its own `/24` inside `10.64.0.0`-`10.99.255.0`, derived from its name, so several stacks fit in one account and region. If you choose another, avoid the ranges DigitalOcean reserves in the region, and `10.42.0.0/16` and `10.43.0.0/16`, which the cluster uses inside the nodes. An existing stack keeps its range.
