# AA SRP<a name="aa-srp"></a>

[![Badge: Version]][aa srp on pypi]
[![Badge: License]][aa srp license]
[![Badge: Supported Python Versions]][aa srp on pypi]
[![Badge: Supported Django Versions]][aa srp on pypi]
![Badge: pre-commit]
[![Badge: pre-commit.ci status]][pre-commit.ci status]
[![Badge: Code Style: black]][black code formatter documentation]
[![Badge: Automated Tests]][automated tests on github]
[![Badge: Code Coverage]][aa srp on codecov]
[![Badge: Translation Status]][weblate engage]
[![Badge: Contributor Covenant]][code of conduct]
[![Discord](https://img.shields.io/discord/399006117012832262?label=discord)](https://discord.gg/fjnHAmk)
[![Alliance Auth Compatibility](https://img.shields.io/badge/Alliance_Auth-v5-brightgreen)](https://gitlab.com/allianceauth/allianceauth)

[![Badge: Buy me a coffee]][ppfeufer on ko-fi]

SRP Module for [Alliance Auth]

______________________________________________________________________

<!-- mdformat-toc start --slug=github --maxlevel=6 --minlevel=2 -->

- [Overview](#overview)
  - [Features](#features)
  - [Screenshots](#screenshots)
    - [Dashboard](#dashboard)
    - [Dashboard (View All)](#dashboard-view-all)
    - [Your SRP Requests](#your-srp-requests)
    - [SRP Requests Overview](#srp-requests-overview)
    - [SRP Request Details](#srp-request-details)
- [Requirements](#requirements)
- [Installation](#installation)
  - [Prerequisites](#prerequisites)
  - [Bare Metal Installation](#bare-metal-installation)
    - [Step 1: Install the Package](#step-1-install-the-package)
    - [Step 2: Configure Alliance Auth](#step-2-configure-alliance-auth)
    - [Step 3: Finalizing the Installation](#step-3-finalizing-the-installation)
  - [Docker Installation](#docker-installation)
    - [Step 1: Add the App](#step-1-add-the-app)
    - [Step 2: Update Your AA Settings](#step-2-update-your-aa-settings)
    - [Step 3: Build Auth and Restart Your Containers](#step-3-build-auth-and-restart-your-containers)
    - [Step 4: Finalizing the Installation](#step-4-finalizing-the-installation)
  - [Common Installation Steps](#common-installation-steps)
    - [Setting up Permissions](#setting-up-permissions)
    - [(Optional) Import From Built-in SRP Module](#optional-import-from-built-in-srp-module)
      - [Bare Metal Installation](#bare-metal-installation-1)
      - [Docker Installation](#docker-installation-1)
    - [(Optional) Settings for Discord Proxy (If Used)](#optional-settings-for-discord-proxy-if-used)
      - [Docker Installation](#docker-installation-2)
- [Updating](#updating)
  - [Bare Metal Installation](#bare-metal-installation-2)
  - [Docker Installation](#docker-installation-3)
- [Permissions](#permissions)
  - [In-Game UI Actions](#in-game-ui-actions)
- [Changelog](#changelog)
  - [5.13.0 - 2026-11-29](#5130---2026-11-29)
    - [Added](#added)
- [Translation Status](#translation-status)
- [Contributing](#contributing)

<!-- mdformat-toc end -->

______________________________________________________________________

## Overview<a name="overview"></a>

### Features<a name="features"></a>

- Overview of SRP links
- Overview of your own SRP requests and their status
- Accepting killmails from [zKillboard], [EveTools Killboard], [EVE-Kill] and the
  "External Link" from your in-game kill report
- SRP Request administration is mostly done via ajax and without page reloads
- Use modern DataTables with filters where ever they're useful
- Tables fully searchable and sortable
- Mandatory reason on SRP reject
- Notifications in AA with detailed information on SRP rejection
- Discord notification via PM to the user on SRP request approval or rejection, if
  either [AA-Discordbot], [Discord Notify] or [Discord Proxy] is installed
- Notify your SRP team (optional) in their Discord channel about new SRP requests, if
  [AA-Discordbot] or [Discord Proxy] is installed
- Open a pilot's information window in your EVE client straight from the SRP requests
  view, and copy the payout amount to the clipboard at the same time
  (needs the ESI scope `esi-ui.open_window.v1`, see [In-Game UI Actions](#in-game-ui-actions))

### Screenshots<a name="screenshots"></a>

#### Dashboard<a name="dashboard"></a>

![Image: AA SRP Dashboard]

#### Dashboard (View All)<a name="dashboard-view-all"></a>

![Image: AA SRP Dashboard (View All)]

#### Your SRP Requests<a name="your-srp-requests"></a>

![Image: Your SRP Requests View]

#### SRP Requests Overview<a name="srp-requests-overview"></a>

![Image: SRP Requests Overview]

#### SRP Request Details<a name="srp-request-details"></a>

![Image: SRP Request Details]

<!-- requirements:generated:start -->

## Requirements<a name="requirements"></a>

> [!NOTE]
>
> All requirements except Python are installed or updated automatically if needed.
>
> If the required Alliance Auth version is higher than your installed version, update Alliance Auth manually first to prevent issues.

| Requirement                                                            | Version constraint |
| ---------------------------------------------------------------------- | ------------------ |
| Python                                                                 | `>=3.11,<3.15`     |
| [Alliance Auth](https://pypi.org/project/allianceauth/)                | `>=5.5,<6`         |
| [Django EVEOnline SDE](https://pypi.org/project/django-eveonline-sde/) | `>=2`              |

<!-- requirements:generated:end -->

## Installation<a name="installation"></a>

### Prerequisites<a name="prerequisites"></a>

> [!IMPORTANT]
>
> Please make sure you meet all prerequisites before you proceed!

- AA SRP is a plugin for Alliance Auth. If you don't have Alliance Auth running
  already, please install it first before proceeding. (see the official
  [Alliance Auth installation guide] for details)
- AA SRP needs at least Alliance Auth v4.12.0

### Bare Metal Installation<a name="bare-metal-installation"></a>

#### Step 1: Install the Package<a name="step-1-install-the-package"></a>

Make sure you're in the virtual environment (venv) of your Alliance Auth
installation Then install the latest release directly from PyPi.

```shell
pip install aa-srp==5.13.0
```

#### Step 2: Configure Alliance Auth<a name="step-2-configure-alliance-auth"></a>

This is fairly simple, just add the following to the `INSTALLED_APPS` of your `local.py`

Configure your AA settings (`local.py`) as follows:

```python
INSTALLED_APPS += [
    # …
    "eve_sde",  # Only if not already added for another app
    "aasrp",
    # …
]

# This line is right below the `INSTALLED_APPS` list, and only if not already added for another app
INSTALLED_APPS = ["modeltranslation"] + INSTALLED_APPS
```

Add the following new task to ensure the SDE data is kept up to date:

```python
if "eve_sde" in INSTALLED_APPS:
    # Run 30 minutes past the hour UTC
    CELERYBEAT_SCHEDULE["EVE SDE :: Check for SDE Updates"] = {
        "task": "eve_sde.tasks.check_for_sde_updates",
        "schedule": crontab(minute="30"),
        "apply_offset": True,
    }

    # Set the following when you have a bare metal installation, or Docker with a
    # non-standard storage for `myauth`
    ESDE_TASK_SPLIT = True
```

#### Step 3: Finalizing the Installation<a name="step-3-finalizing-the-installation"></a>

Run static files collection and migrations

Migrate and populate SDE:

```shell
python manage.py migrate eve_sde
python manage.py esde_load_sde
```

Migare the app and run static collection:

```shell
python manage.py migrate aasrp
python manage.py collectstatic --noinput
```

Restart your supervisor services for Auth

### Docker Installation<a name="docker-installation"></a>

#### Step 1: Add the App<a name="step-1-add-the-app"></a>

Add the app to your `conf/requirements.txt`

```requirements
aa-srp==5.13.0
```

#### Step 2: Update Your AA Settings<a name="step-2-update-your-aa-settings"></a>

Configure your AA settings as (`conf/local.py`) follows:

```python
INSTALLED_APPS += [
    # …
    "eve_sde",  # Only if not already added for another app
    "aasrp",
    # …
]

# This line is right below the `INSTALLED_APPS` list, and only if not already added for another app
INSTALLED_APPS = ["modeltranslation"] + INSTALLED_APPS
```

Add the following new task to ensure the SDE data is kept up to date:

```python
if "eve_sde" in INSTALLED_APPS:
    # Run 30 minutes past the hour UTC
    CELERYBEAT_SCHEDULE["EVE SDE :: Check for SDE Updates"] = {
        "task": "eve_sde.tasks.check_for_sde_updates",
        "schedule": crontab(minute="30"),
        "apply_offset": True,
    }

    # Set the following when you have a bare metal installation, or Docker with a
    # non-standard storage for `myauth`
    ESDE_TASK_SPLIT = True
```

#### Step 3: Build Auth and Restart Your Containers<a name="step-3-build-auth-and-restart-your-containers"></a>

```shell
docker compose build --no-cache
docker compose --env-file=.env up -d
```

#### Step 4: Finalizing the Installation<a name="step-4-finalizing-the-installation"></a>

Run migrations and copy static files:

```shell
docker compose exec allianceauth_gunicorn bash

auth migrate eve_sde
auth esde_load_sde

auth migrate aasrp
auth collectstatic
```

### Common Installation Steps<a name="common-installation-steps"></a>

#### Setting up Permissions<a name="setting-up-permissions"></a>

Now it's time to set up access permissions for your new SRP module. You can do so in
your admin backend in the AA SRP section. Read the [Permissions](#permissions)
section for more information about the available permissions.

#### (Optional) Import From Built-in SRP Module<a name="optional-import-from-built-in-srp-module"></a>

> [!NOTE]
>
> This step is only needed when you have been using the built-in SRP module until now.
>
> The import process can be done at any given time and doesn't necessarily have to be during the installation.

> [!IMPORTANT]
>
> Make sure you don't have any open SRP requests before. All SRP links in the built-in
> module will be closed during the import process, to make sure to not import any
> duplicates.

To import your SRP information from the built-in SRP module, run the following:

##### Bare Metal Installation<a name="bare-metal-installation-1"></a>

```shell
python manage.py aasrp_migrate_srp_data
```

##### Docker Installation<a name="docker-installation-1"></a>

```shell
docker compose exec allianceauth_gunicorn bash

auth aasrp_migrate_srp_data
```

#### (Optional) Settings for Discord Proxy (If Used)<a name="optional-settings-for-discord-proxy-if-used"></a>

> [!NOTE]
>
> This step is only needed if you want to use Discord notifications and have
> [Discord Proxy] installed.

If you are using [Discord Proxy] to send Discord messages, you can configure the host and port in your `local.py` settings.

| Name                | Description                                      | Default     |
| ------------------- | ------------------------------------------------ | ----------- |
| `DISCORDPROXY_HOST` | Hostname used to communicate with Discord Proxy. | `localhost` |
| `DISCORDPROXY_PORT` | Port used to communicate with Discord Proxy.     | `50051`     |

##### Docker Installation<a name="docker-installation-2"></a>

If you have [Discord Proxy] installed via Docker ([see here](https://discordproxy.readthedocs.io/en/latest/operations.html#docker-aa4)), you should set the
following:

```python
DISCORDPROXY_HOST = "allianceauth_discordproxy"
```

## Updating<a name="updating"></a>

### Bare Metal Installation<a name="bare-metal-installation-2"></a>

To update your existing installation of AA SRP, first enable your virtual environment
(venv) of your Alliance Auth installation.

Then run the following command to update AA SRP to the latest version.

```shell
pip install aa-srp==5.13.0

python manage.py collectstatic
python manage.py migrate

redis-cli flushall
```

Restart your supervisor services for Auth.

### Docker Installation<a name="docker-installation-3"></a>

To update your existing installation of AA SRP, first update the version in your
`conf/requirements.txt` to the latest version.

```requirements
aa-srp==5.13.0
```

Then build your Auth container and restart your containers.

```shell
docker compose build
docker compose --env-file=.env up -d
```

After that, run the following commands to update your database and static files:

```shell
docker compose exec allianceauth_gunicorn bash

auth collectstatic
auth migrate
```

## Permissions<a name="permissions"></a>

| ID                    | Description                  | Notes                                                                                                       |
| --------------------- | ---------------------------- | ----------------------------------------------------------------------------------------------------------- |
| `basic_access`        | Can access the AA SRP module | Your line members should have this permission.                                                              |
| `create_srp`          | Can create new SRP links     | Your FCs should have this permission.                                                                       |
| `manage_srp`          | Can manage SRP               | Users with this permission can manage the AA SRP Module. Like changing and removing SRP links and requests. |
| `manage_srp_requests` | Can manage SRP requests      | Users with this permission can manage the SRP requests. Like changing and removing SRP requests.            |

### In-Game UI Actions<a name="in-game-ui-actions"></a>

SRP managers (`manage_srp` or `manage_srp_requests`) can open a pilot's information
window in their EVE client from the SRP requests view. The same click copies the
payout amount to the clipboard, ready to paste into the "Give ISK" window.

To use it:

- Make sure the ESI scope `esi-ui.open_window.v1` is enabled for your EVE SSO
  application on the [EVE Developers](https://developers.eveonline.com/applications)
  site.
- Go to "My settings" in the SRP module, click "Add character for in-game UI actions"
  and log in with the character you play on.
- Select that character as your "In-game UI character" and save.

The button is only shown once a character is selected. The character has to be logged
in to EVE for the window to open.

<!-- changelog:generated:start -->

## Changelog<a name="changelog"></a>

### [5.13.0](https://github.com/ppfeufer/aa-srp/compare/v5.12.0...v5.13.0) - 2026-11-29<a name="5130---2026-11-29"></a>

#### Added<a name="added"></a>

- Internal debrief link (optional) to SRP links, which can be used to link to a debrief
  discussion for the fleet, so that the SRP team can get more information (e.g.,
  potential fitting changes) that might be relevant for their decision on whether to
  approve or deny the SRP request
- Access to SRP link edit for FCs; FCs can now edit their own SRP links, but not those
  of other FCs, to update the links to the AAR/BR and internal debrief

See the [full changelog](https://github.com/ppfeufer/aa-srp/blob/master/CHANGELOG.md).

<!-- changelog:generated:end -->

## Translation Status<a name="translation-status"></a>

[![Translation status](https://weblate.ppfeufer.de/widget/alliance-auth-apps/aa-srp/matrix-auto.svg)](https://weblate.ppfeufer.de/engage/alliance-auth-apps/)

Do you want to help translate this app into your language or improve the existing
translation? - [Join our team of translators][weblate engage]!

## Contributing<a name="contributing"></a>

You want to contribute to this project? That's cool!

Please make sure to read the [Contribution Guidelines].\
(I promise, it's not much, just some basics)

<!-- Links -->

[aa srp license]: https://github.com/ppfeufer/aa-srp/blob/master/LICENSE
[aa srp on codecov]: https://codecov.io/gh/ppfeufer/aa-srp
[aa srp on pypi]: https://pypi.org/project/aa-srp/
[aa-discordbot]: https://github.com/pvyParts/allianceauth-discordbot "AA-Discordbot"
[alliance auth]: https://gitlab.com/allianceauth/allianceauth "Alliance Auth"
[alliance auth installation guide]: https://allianceauth.readthedocs.io/en/latest/installation/allianceauth.html "Alliance Auth installation guide"
[automated tests on github]: https://github.com/ppfeufer/aa-srp/actions/workflows/automated-checks.yml
[badge: automated tests]: https://github.com/ppfeufer/aa-srp/actions/workflows/automated-checks.yml/badge.svg "Automated Tests"
[badge: buy me a coffee]: https://ko-fi.com/img/githubbutton_sm.svg "Buy me a coffee"
[badge: code coverage]: https://codecov.io/gh/ppfeufer/aa-srp/branch/master/graph/badge.svg "Code Coverage"
[badge: code style: black]: https://img.shields.io/badge/code%20style-black-000000.svg "Code Style: black"
[badge: contributor covenant]: https://img.shields.io/badge/Contributor%20Covenant-2.1-4baaaa.svg "Contributor Covenant"
[badge: license]: https://img.shields.io/github/license/ppfeufer/aa-srp "License"
[badge: pre-commit]: https://img.shields.io/badge/pre--commit-enabled-brightgreen?logo=pre-commit&logoColor=white "pre-commit"
[badge: pre-commit.ci status]: https://results.pre-commit.ci/badge/github/ppfeufer/aa-srp/master.svg "pre-commit.ci status"
[badge: supported django versions]: https://img.shields.io/pypi/djversions/aa-srp?label=django "Supported Django Versions"
[badge: supported python versions]: https://img.shields.io/pypi/pyversions/aa-srp "Supported Python Versions"
[badge: translation status]: https://weblate.ppfeufer.de/widget/alliance-auth-apps/aa-srp/svg-badge.svg "Translation Status"
[badge: version]: https://img.shields.io/pypi/v/aa-srp?label=release "Version"
[black code formatter documentation]: http://black.readthedocs.io/en/latest/
[code of conduct]: https://github.com/ppfeufer/aa-srp/blob/master/CODE_OF_CONDUCT.md
[contribution guidelines]: https://github.com/ppfeufer/aa-srp/blob/master/CONTRIBUTING.md "Contribution Guidelines"
[discord notify]: https://gitlab.com/ErikKalkoken/aa-discordnotify "Discord Notify"
[discord proxy]: https://gitlab.com/ErikKalkoken/discordproxy "Discord Proxy"
[eve-kill]: https://eve-kill.com/ "EVE-Kill"
[evetools killboard]: https://kb.evetools.org/ "EveTools Killboard"
[image: aa srp dashboard]: https://raw.githubusercontent.com/ppfeufer/aa-srp/master/docs/images/aa-srp-dashboard.jpg "AA SRP Dashboard"
[image: aa srp dashboard (view all)]: https://raw.githubusercontent.com/ppfeufer/aa-srp/master/docs/images/aa-srp-dashboard-view-all.jpg "AA SRP Dashboard (View All)"
[image: srp request details]: https://raw.githubusercontent.com/ppfeufer/aa-srp/master/docs/images/aa-srp-request-details.jpg "SRP Request Details"
[image: srp requests overview]: https://raw.githubusercontent.com/ppfeufer/aa-srp/master/docs/images/aa-srp-requests-overview.jpg "SRP Requests Overview"
[image: your srp requests view]: https://raw.githubusercontent.com/ppfeufer/aa-srp/master/docs/images/aa-srp-your-requests.jpg "Your SRP Requests View"
[ppfeufer on ko-fi]: https://ko-fi.com/N4N8CL1BY
[pre-commit.ci status]: https://results.pre-commit.ci/latest/github/ppfeufer/aa-srp/master "pre-commit.ci"
[weblate engage]: https://weblate.ppfeufer.de/engage/alliance-auth-apps/
[zkillboard]: https://zkillboard.com/ "zKillboard"
