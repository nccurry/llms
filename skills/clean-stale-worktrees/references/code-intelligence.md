# Retire a checkout's code intelligence state

Before removing the directory, record the canonical checkout path and any
index alias. Stop only Serena sessions you own and release only index
readers you own. Keep and report entries whose ownership, location, or
use is unclear.

Stop checkout removal if anything still uses the checkout or if an
in-tree code intelligence resource has unresolved ownership, location, or
use. Check ignored directories such as `.gitnexus` too. Record what needs
review and who can release it before removing the checkout.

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
