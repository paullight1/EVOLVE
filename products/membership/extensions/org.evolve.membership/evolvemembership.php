<?php
/** Evolve Membership presentation extension; licensed under AGPL-3.0. */
function _evolvemembership_resources() {
  $resources = Civi::resources();
  $resources->addVars('evolveMembership', [
    'name' => 'Evolve Membership',
    'logoUrl' => $resources->getUrl('org.evolve.membership', 'images/evolve-logo.svg'),
  ]);
  $resources->addStyleFile('org.evolve.membership', 'css/evolve.css');
  $resources->addScriptFile('org.evolve.membership', 'js/evolve.js');
}
function evolvemembership_civicrm_pageRun(&$page) {
  _evolvemembership_resources();
}
function evolvemembership_civicrm_buildForm($formName, &$form) {
  _evolvemembership_resources();
}
