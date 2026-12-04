<?php
/** Run with drush php:script configure.php after enabling evolve_farm_brand. */
// SPDX-License-Identifier: GPL-2.0-or-later
\Drupal::configFactory()->getEditable('system.site')->set('name', 'Evolve Aquaculture')->save();
$path = \Drupal::service('extension.list.module')->getPath('evolve_farm_brand');
\Drupal::configFactory()->getEditable('gin.settings')->set('logo.use_default', FALSE)
  ->set('logo.path', $path . '/aquaculture-logo.svg')->save();
