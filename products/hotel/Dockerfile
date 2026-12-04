FROM php:8.3-apache-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends \
    libcurl4-openssl-dev libpng-dev libjpeg62-turbo-dev libfreetype6-dev \
    libxml2-dev libzip-dev libicu-dev libonig-dev libmcrypt-dev \
    && docker-php-ext-configure gd --with-freetype --with-jpeg \
    && docker-php-ext-install -j2 pdo_mysql mysqli curl dom gd soap zip intl mbstring opcache \
    && pecl install mcrypt-1.0.7 && docker-php-ext-enable mcrypt \
    && a2enmod rewrite headers && rm -rf /var/lib/apt/lists/*
COPY core/ /var/www/html/
COPY deploy/apache.conf /etc/apache2/sites-available/000-default.conf
COPY scripts/ /opt/evolve/bin/
RUN printf 'memory_limit=256M\nupload_max_filesize=32M\npost_max_size=32M\nmax_execution_time=500\n' > /usr/local/etc/php/conf.d/evolve.ini \
    && chown -R www-data:www-data /var/www/html \
    && chmod +x /opt/evolve/bin/entrypoint.sh
ENTRYPOINT ["/opt/evolve/bin/entrypoint.sh"]
CMD ["apache2-foreground"]
