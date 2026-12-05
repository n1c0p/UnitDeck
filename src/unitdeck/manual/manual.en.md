# UnitDeck manual

UnitDeck manages the services of **systemd**: the programs your system starts in the background, such as a web server, a database, a backup that runs at night. It does what you would otherwise do with `systemctl`, `journalctl` and an editor opened with `sudo`, in one window or in one terminal screen.

There are two interfaces with the same functions: the **desktop application** (`unitdeck`) and the **terminal interface** (`unitdeck-tui`). This manual describes the desktop application first; the section *Terminal interface* lists the keys that do the same things.

UnitDeck never runs as administrator. It runs as you, and asks for a password only when an action needs it. If you start it with `sudo`, it refuses to start.

## The service list

![The main window: the system services tab](gui-main.png)

The window has two tabs:

- **System services**: services of the whole machine, started at boot. Changing them needs the administrator password.
- **User services**: services of your own account, started when you log in. No password is needed.

Each row is a service. The columns are:

| Column | Meaning |
|---|---|
| **Name** | The unit name, ending in `.service` |
| **Description** | The description written in the unit file |
| **Load** | `loaded` when systemd has read the unit file; **not loaded** when the file exists but is not in use |
| **State** | `active (running)` in green, `failed` in red, `inactive (dead)` when stopped |
| **Startup** | `enabled` starts at boot, `disabled` does not, `static` is started only by other units, `masked` cannot be started at all |
| **Actions** | The buttons described in the next section |

The list updates by itself when a service changes state: there is nothing to refresh by hand.

Above the list:

- **Search by name or description…** filters the rows while you type.
- The filter next to it shows **All**, **Active**, **Inactive** or **Failed** services, or only those **Created by me**.
- **New service** creates a service, see *Creating a service*.
- **Reload configuration** makes systemd read again the unit files changed on disk (`daemon-reload`). UnitDeck does it by itself after its own changes; use it after editing a file with another program.
- **Refresh** reads the list again.

## Actions on a service

Each row ends with five buttons: **Start**, **Stop**, **Restart**, **Edit** and **More actions**. A button is grey when the action makes no sense in the current state, for example Start on a running service.

**More actions**, or a right click on the row, opens the complete menu:

- **Reload** asks the service to read its configuration again without stopping, when the service supports it.
- **Enable at boot** and **Disable at boot** decide whether the service starts with the system.
- **Mask** forbids every start, including those requested by other services; **Unmask** removes the ban.
- **Reset failed state** clears the *failed* mark after you have dealt with the problem.
- **Show logs** opens the messages of the service. A double click on the row does the same.
- **Restore original** removes your changes to a packaged service.
- **Delete** removes a service you created. It cannot be undone, and UnitDeck asks for confirmation.

On the selected row the keyboard works too: `Ctrl+S` starts, `Ctrl+T` stops, `Ctrl+R` restarts, `Ctrl+L` opens the logs, `Ctrl+E` edits.

While an action is running the row is busy and its buttons are disabled. The result is written in the status bar at the bottom. When an action fails, the message says why in plain words, for example *the service failed, check its logs*.

## When a password is asked

On **user services** never.

On **system services** the usual system dialog appears and asks for the administrator password. It is the same dialog other programs use: UnitDeck does not see what you type.

- Starting, stopping, enabling and similar actions are authorized one at a time.
- Saving, restoring or deleting a system unit file is done by a small helper program; after the first password the authorization is kept for a few minutes, so a series of changes does not ask again every time.

If you cancel the dialog nothing happens and the status bar reports *authorization denied*.

## Editing a service

Select a service and press **Edit**. What gets written depends on whose service it is.

![A service of your own, edited directly, with a misspelled directive flagged](gui-editor.png)

**A service you created** is edited directly: the window shows its file and saves it in place.

**A service installed by a package** is not touched. UnitDeck writes a *drop-in*: a small file named `override.conf` next to the original, holding only the directives you change. The package can be upgraded and your changes stay. This is what `systemctl edit` does.

![A drop-in for a packaged service: only the changed directives](gui-dropin.png)

In a drop-in, a directive that accepts several values, such as `ExecStart=`, is added to the original ones. To replace them, first write the directive empty and then the new value:

```ini
[Service]
ExecStart=
ExecStart=/usr/bin/my-program --new-option
```

The checkbox **Edit a full copy of the unit instead of a drop-in** copies the whole file instead. It is not recommended: from then on, upgrades of the package no longer reach that service.

The window has three tabs over the same file:

- **Builder** shows the sections `[Unit]`, `[Service]` and `[Install]` as groups of fields, with a preview of the file on the right. Choose a directive in the list at the bottom of a group and press **Add**; **Info** explains what it is for, with an example. Each row has a grip to drag it to another position, a button that describes the directive and one that removes it.
- **Text** is the file as text, for writing by hand or pasting.
- **Effective configuration** shows what systemd uses in the end: the original file plus every drop-in.

Changes in the Builder appear at once in the text; changes in the text reach the Builder when you go back to it. Comments and directives UnitDeck does not know are kept as they are.

While you type, a warning sign marks values that look wrong: a duration that is not a duration, a relative path where an absolute one is needed, a user that does not exist, a directive name with a typo, with a suggestion such as *Did you mean Restart?*. A warning never prevents saving.

**Verify** checks the file with `systemd-analyze verify` and shows the outcome under the editor. **Save** verifies first, and asks for confirmation if there are errors. After saving, if the service is running, UnitDeck offers to restart it so the new configuration takes effect.

To go back, use **Restore original** from **More actions**: it removes every drop-in and local copy of that service.

## Creating a service

Press **New service** in the tab where the service belongs: *System services* for something that must run for the whole machine, *User services* for something of your own.

![The new service wizard: the editor prefilled from a template](gui-new-service.png)

1. **Name and template.** Give a name, without `.service`, and choose a template: an empty service, a task that runs once, a long-running service restarted when it fails, a network share mounted at login.
2. **Guided fields**, only for templates that need specific data, such as the server and the share name.
3. **Service.** The same editor as *Editing a service*, already filled in. At least `ExecStart=`, the command to run, must be set. **Verify** checks the result.
4. **Final options.** **Enable at boot** and **Start now**, and the path where the file will be written.

User services are written in `~/.config/systemd/user`, system services in `/etc/systemd/system`.

In a system service, a program without `User=` and `Group=` runs as administrator. Set them whenever the program does not need those privileges.

## Reading the logs

**Show logs**, or a double click on the row, opens the journal of that service.

![The journal of a failed service, errors in red](gui-logs.png)

- **Priority** shows only the messages of that severity or worse. Errors are red, warnings yellow.
- **Lines** sets how many of the latest lines to load.
- **Follow (live)** keeps the window updated while the service writes new messages.
- **Reload** reads the journal again.

When a service fails, this is the first place to look: the last lines usually say why.

## User services and lingering

User services normally run only while you are logged in, and stop when you log out.

The **Linger** checkbox in the *User services* tab changes that: with lingering on, your services start at boot and keep running without an open session. It is what `loginctl enable-linger` does, and it is the setting to use for a service that must always run on a machine nobody logs in to.

## Settings and updates

The **Settings** menu holds:

- **Language**: the language of the system, English or Italian. The change is immediate.
- **Check for updates at startup**: when on, UnitDeck asks GitHub whether a newer version exists a few seconds after starting. Nothing else is sent.

The **Info** menu holds this manual (also with `F1`), **Check for updates…** to look for a new version at any time, and the version and licence of the program.

When a new version exists, a window shows what changed. **Download and install** downloads the packages, checks their integrity and installs them; the system asks for the administrator password. **Restart UnitDeck** then opens the new version.

## Terminal interface

`unitdeck-tui` offers the same functions in a terminal, also on a machine without a desktop or over SSH. The two tabs and the columns are the same; the actions are single keys, the most common ones listed in the bottom line.

| Key | Action |
|---|---|
| `Tab`, arrow keys | Move between the tabs and along the list |
| `/` | Search by name or description |
| `f` | Change the filter: all, active, inactive, failed, created by me |
| `s`, `x`, `r` | Start, stop, restart |
| `e` | Enable or disable at boot |
| `m` | Mask or unmask |
| `z` | Reset the failed state |
| `l` | Logs; inside, `f` follows them live |
| `Ctrl+E` | Edit the service |
| `n` | New service |
| `v` | Restore original |
| `Del` | Delete a service you created |
| `g` | Lingering on or off, in the user tab |
| `d` | Reload the configuration (`daemon-reload`) |
| `F5` | Refresh the list |
| `F1` | This manual |
| `q` | Quit |

In the editor:

| Key | Action |
|---|---|
| `F2`, `F3`, `F4` | Builder, Text, Effective configuration |
| `F1` | Explain the selected directive |
| `F8` | Remove the selected directive |
| `Ctrl+Up`, `Ctrl+Down` | Move the directive up or down |
| `Ctrl+T` | Switch between drop-in and full copy, for a packaged service |
| `Ctrl+V` | Verify |
| `Ctrl+S` | Verify and save |
| `Esc` | Cancel |

In a graphical session the password is asked by the usual system dialog. On a text console or over SSH there is no dialog: the screen is cleared for a moment and the password is asked in the terminal, as `systemctl` does, then the interface comes back.

The terminal interface follows the language of the system.

## If something goes wrong

**A service does not start.** Open its logs: the reason is in the last lines. After fixing it, **Reset failed state** clears the red mark.

**"start requests repeated too quickly".** The service failed several times in a row and systemd stopped retrying. Wait ten seconds, or use **Reset failed state**, then start it again.

**Nothing happens after the password.** Check the status bar: *authorization denied* means the dialog was cancelled or the password was wrong.

**"the privileged helper is not installed".** The package `unitdeck-common` is missing. Install it together with `unitdeck` or `unitdeck-tui`.

**A change is not applied.** A running service keeps its old configuration until it is restarted. Restart it, or use **Reload** if the service supports it.

**A service I edited misbehaves.** **Restore original** brings a packaged service back to the version of the package. For a service you created, open **Edit** and correct it: **Verify** points at the lines systemd does not accept.

Questions and problems: `https://github.com/n1c0p/UnitDeck/issues`
