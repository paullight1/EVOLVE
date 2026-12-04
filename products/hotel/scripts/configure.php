<?php
/** Enable Evolve Hotel after completing QloApps' installer. CLI only. */
if (PHP_SAPI !== 'cli') { http_response_code(403); exit('CLI only'); }
$root = getenv('EVOLVE_HOTEL_ROOT') ?: '/var/www/html';
if (!is_file($root.'/config/settings.inc.php')) {
    fwrite(STDERR, "Complete the hotel installer before enabling Evolve branding.\n"); exit(1);
}
require_once $root.'/config/config.inc.php';
$module = Module::getInstanceByName('evolvebrand');
if (!$module || (!Module::isInstalled('evolvebrand') && !$module->install())) {
    fwrite(STDERR, "Could not install the Evolve Hotel module.\n"); exit(1);
}
if (!$module->enable()) { fwrite(STDERR, "Could not enable Evolve Hotel.\n"); exit(1); }
$adminPath = getenv('EVOLVE_ADMIN_PATH') ?: 'hotel-admin';
if (!preg_match('/^[a-zA-Z][a-zA-Z0-9_-]{5,63}$/', $adminPath) || $adminPath === 'install-dev') {
    fwrite(STDERR, "Invalid EVOLVE_ADMIN_PATH. Use 6-64 letters, digits, underscores or hyphens.\n"); exit(1);
}
if ($adminPath !== 'admin-dev' && is_dir($root.'/admin-dev') && !is_dir($root.'/'.$adminPath)) {
    if (!rename($root.'/admin-dev', $root.'/'.$adminPath)) { fwrite(STDERR, "Could not move admin directory.\n"); exit(1); }
}
$disabled = '/var/lib/evolve/installer-disabled';
if (is_dir($root.'/install-dev')) {
    if (!is_dir(dirname($disabled))) mkdir(dirname($disabled), 0750, true);
    if (is_dir($disabled) || !rename($root.'/install-dev', $disabled)) {
        fwrite(STDERR, "Could not move installer outside the web root.\n"); exit(1);
    }
}
if (file_put_contents($root.'/config/evolve_installation.lock', "Configured Evolve Hotel\n") === false) {
    fwrite(STDERR, "Could not persist installer lock.\n"); exit(1);
}
echo "Evolve Hotel branding enabled. Administration: /".$adminPath."/\n";
