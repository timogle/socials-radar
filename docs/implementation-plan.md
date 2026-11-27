# Initial release plan

1. Establish the portable installation contract, provider boundaries, example bindings, and contribution and disclosure policies.
2. Localize the vendored Todo plugin and implement a tested WhatsApp reference transport. These components can be verified independently against the installation contract.
3. Check repository contents and automated tests, then push to a private repository. Confirm visibility and remote commit from GitHub.

## Reddit and WhatsApp verification

1. Extend the installation contract and example bindings with an independently scheduled Reddit source.
2. Exercise the WhatsApp send and signed receipt flow with realistic fixtures. Run a live test only with an authorized test sender and recipient.
3. Run the repository checks and record the live verification result separately from fixture results.
