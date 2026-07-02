# MemberPass
This is the implementation of the MemberPass Service Plattform.
MemberPass originates from a personal project, the idea of which is to create a social plattform for distributed mobile access services.

The platform is meant to be used exclusively on mobile devices.
It enables a user to create a "digital pass" which they can use as access capability in social events.
MemberPass can additionally be understood as a social network, as a payment and as a negotiation platform.
This allows users to manage their "digital passes" amongst each other, and to independently set prices for passes they can sell to other users.

The backend directory of this project shows how to implement:
- a local server
- a remote proxy for forwarding IPv6 packets as IPv4 packets to the local server (and vice-versa)
- the entire MemberPass server logic
- utilities for QR-Code generation, video and image compression
- Paypal payment processing logic and processor integration

All the UI is implemented in the root directory.
