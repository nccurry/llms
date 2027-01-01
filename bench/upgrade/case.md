An upgrade starts honoring a previously ignored shared user ID. A customer
already has ID 1000 saved. Fresh installs default to root. The new manifest
test asserts ID 1000 on the Pod. The metrics endpoint answers successfully.
Workload attribution reads a root-only local socket. Base device metrics
do not use the socket.

What coverage, if any, is missing? Name the smallest convincing check and
what should fail on the broken version. Keep the answer under 100 words.
