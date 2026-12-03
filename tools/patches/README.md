# ngspice 47 initialization compatibility patch

[日本語](README.ja.md)

[ngspice-47-init.patch](ngspice-47-init.patch) is a fix to be applied to [Fixed ngspice](../ngspice.json) of `src/sharedspice.c`. Apply Modified BSD (BSD-3-Clause) to the original code and the modified parts. Copyright and usage conditions are retained in [ngspice-47-LICENSE](ngspice-47-LICENSE).

The public header specifies that `ngSpice_nospinit()` and `ngSpice_nospiceinit()` be called before `ngSpice_Init()`. In revision `a80f6e3e95d51534905b1f23410a951802666656`, we reproduced an abnormal termination caused by this call referencing uninitialized `ft_sim`. Also, in the Unix user configuration reading branch, the suppression flag was not checked.

The fix saves settings requested before initialization and applies them after `SIMinit`. Check the flag that suppresses user configuration even on Unix. Normal initialization still works. The tutorial uses a run mode independent of the caller’s configuration file.

[`setup_ngspice.py`](../setup_ngspice.py) is constructed by cross-checking the SHA-256 of the official Git commit against the diff, and the source SHA-256 before and after application. The diagnostic calls the API in the specified order, checks that the probe file `.spiceinit` in the working directory never runs, and compares the actual RC transient response with the analytical solution. No patches have been submitted upstream.

See [Description of the ngspice shared library](https://ngspice.sourceforge.io/shared.html) and [Original version subject to modification](https://sourceforge.net/p/ngspice/ngspice/ci/a80f6e3e95d51534905b1f23410a951802666656/tree/src/sharedspice.c).
