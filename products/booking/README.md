# Evolve Booking

Self-hosted appointment scheduling for EvolveLabX partners. Customers choose a service, provider, date and time, review their details and receive a confirmation with a link to manage their appointment. The confirmation and change page show the saved time in the customer's time zone. Existing lead-time limits still apply.

## Install the release archive

Extract the zip to a PHP web host. Create a MySQL or MariaDB database and a dedicated database user. Copy `config-sample.php` to `config.php`, then set the public base URL and database credentials. Give the PHP process write access to `storage/`. Open the base URL and complete the installer. The archive includes the compiled UI and PHP dependencies.

## Run the source locally

From this directory, use Docker Compose with its development database and web server.

```sh
cp config-sample.php config.php
docker compose up -d mysql php-fpm nginx
docker compose logs -f php-fpm
```

When PHP-FPM reports it is ready, open [localhost](http://localhost) and complete installation. The PHP container installs Composer and npm dependencies and compiles assets on first start. Edit the company name during installation or through Settings afterward. Partners can set their product title via `Config::PRODUCT_NAME` in `config.php`. The public page also uses the configured company logo and color.

For another port, set `NGINX_PORT` when starting Compose and update `Config::BASE_URL` to the matching origin. Configure your own database credentials and mail delivery when deploying. The development services use sample passwords.

## Build and check

With Node 22 or newer, Composer 2, PHP 8.2+ and the PHP extensions listed in `composer.json` (plus `mysqli` for MySQL), run:

```sh
npm ci
composer install
npx gulp compile
composer test
npm run build
```

The release archive is `evolve-booking-1.6.1.zip`. Database configuration, generated bundles and dependency directories are excluded from Git. To check scheduling, book an available slot, open the manage link on the receipt, pick another time and verify the updated receipt. Calendar-provider synchronization and outbound email require integration credentials.

Verified on PHP 8.5 and MariaDB 11.4. The 95 PHPUnit tests passed with 140 assertions and seven PHP deprecation notices. A 390px Chromium browser completed installation, created an appointment in Europe/Berlin, and changed its time using the confirmation link. The database retained the same appointment record.

## Upstream and license

Imported from Alex Tselegidis’s Easy!Appointments release 1.6.1, commit `d30cba6d90772e3a76dcba358322e55746704339`. The code uses GPL-3.0 and upstream content uses CC BY 3.0. [Source snapshot](https://github.com/alextselegidis/easyappointments/tree/d30cba6d90772e3a76dcba358322e55746704339) · [License](LICENSE) · [Upstream project notes and attribution](UPSTREAM.md)
