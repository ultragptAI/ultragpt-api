# Security policy

## Reporting a vulnerability

**Do not report vulnerabilities in public issues, discussions or pull requests.**

Email **support@ultragpt.pro** with **"Security"** in the subject line. Include a description, steps to reproduce and the impact you expect. The full process, scope and safe-harbour terms are on the [official disclosure page](https://ultragpt.pro/security#disclosure).

When testing, use only accounts and keys you control. Do not access other users' data and do not run denial-of-service or load tests.

## Leaked API key

If a key is exposed (committed, pasted, logged or screenshotted):

1. Revoke or rotate it immediately in the [developer portal](https://developers.ultragpt.pro/). A revoked key stops working at once.
2. Check recent usage for anything you don't recognise.
3. Remove the key from the repository history — deleting it in a new commit is not enough.

## What not to post publicly

API keys, access tokens, `.env` files, personal information, customer data, full request logs or private application source code.

For non-security questions, see [developer support](https://developers.ultragpt.pro/support).
