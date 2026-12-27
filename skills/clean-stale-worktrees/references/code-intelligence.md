# Retire a checkout's code intelligence state

Before removing the directory, record the canonical checkout path and any
index alias. Close the Serena process and release index readers you own.
Keep and report entries whose ownership, location, or use is unclear.

- Remove an idle, owned Serena registration with
  `serena project remove "<absolute checkout path>"`. Verify the printed path.
  Serena 2.1.0 resolves paths against existing directories. Leave a
  missing-path entry for review if the exact registration cannot be identified.
- Preview GitNexus removal with `gitnexus remove "<absolute checkout path>"`.
  Check its displayed checkout and storage paths, then repeat with `--force`
  only for the confirmed idle, owned index. Verify the named entry is gone
  and any same-name checkout still has its own index.

Use the same launcher, Serena home, and GitNexus storage configuration used to
register the checkout. With the managed llms setup, run the commands from the
llms checkout using `task tools:run TOOL=serena -- project remove "<absolute checkout path>"`
and `task tools:run TOOL=gitnexus -- remove "<absolute checkout path>"`.
