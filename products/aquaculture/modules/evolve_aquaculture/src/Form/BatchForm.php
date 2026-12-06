<?php

declare(strict_types=1);

namespace Drupal\evolve_aquaculture\Form;

use Drupal\Core\Form\FormBase;
use Drupal\Core\Form\FormStateInterface;
use Drupal\Core\Database\IntegrityConstraintViolationException;
use Drupal\evolve_aquaculture\BatchRepository;
use Drupal\evolve_aquaculture\Ledger;
use Symfony\Component\DependencyInjection\ContainerInterface;

/**
 * Register a batch from real farmOS water and animal assets.
 *
 * SPDX-License-Identifier: GPL-2.0-or-later
 */
final class BatchForm extends FormBase {

  public function __construct(private readonly BatchRepository $repository) {}

  public static function create(ContainerInterface $container) {
    return new static($container->get('evolve_aquaculture.repository'));
  }

  public function getFormId(): string {
    return 'evolve_aquaculture_register_batch';
  }

  public function buildForm(array $form, FormStateInterface $form_state): array {
    $form['intro'] = ['#markup' => $this->t('Create one native farmOS animal asset for each fish batch and a water asset for the pond. One animal asset can be registered only once.')];
    $form['name'] = ['#type' => 'textfield', '#title' => $this->t('Batch name'), '#required' => TRUE, '#maxlength' => 140];
    foreach (['pond_id' => ['water', 'Pond / water asset'], 'animal_id' => ['animal', 'Fish-group animal asset']] as $key => [$bundle, $label]) {
      $form[$key] = ['#type' => 'entity_autocomplete', '#title' => $this->t($label), '#target_type' => 'asset',
        '#selection_settings' => ['target_bundles' => [$bundle => $bundle]], '#required' => TRUE];
    }
    $form['species'] = ['#type' => 'select', '#title' => $this->t('Species'), '#options' => [
      'Catfish' => 'Catfish', 'Tilapia' => 'Tilapia', 'Other' => 'Other',
    ], '#required' => TRUE];
    $form['count'] = ['#type' => 'number', '#title' => $this->t('Initial fish count'), '#min' => 1, '#max' => Ledger::MAX_FISH, '#step' => 1, '#required' => TRUE];
    $form['biomass_kg'] = ['#type' => 'textfield', '#title' => $this->t('Opening biomass (kg)'), '#required' => TRUE, '#maxlength' => 16,
      '#description' => $this->t('Use up to three decimal places; for example, 125.500.')];
    $form['reference'] = ['#type' => 'textfield', '#title' => $this->t('Stocking evidence reference'), '#required' => TRUE, '#maxlength' => 140];
    $form['limits'] = ['#type' => 'details', '#title' => $this->t('Farm-defined operational water limits'), '#open' => TRUE,
      '#description' => $this->t('Set limits using your farm protocol and species expertise. These are flags for staff review, not universal biological thresholds. Values are fixed for this batch in this release.')];
    foreach (['do_min' => 'Minimum dissolved oxygen (mg/L)', 'ph_min' => 'Minimum pH', 'ph_max' => 'Maximum pH',
      'tan_max' => 'Maximum total ammonia nitrogen (mg/L)', 'temp_min' => 'Minimum temperature (°C)', 'temp_max' => 'Maximum temperature (°C)'] as $key => $label) {
      $form['limits'][$key] = ['#type' => 'textfield', '#title' => $this->t($label), '#required' => TRUE, '#maxlength' => 12];
    }
    $form['actions'] = ['#type' => 'actions', 'submit' => ['#type' => 'submit', '#value' => $this->t('Register batch')]];
    return $form;
  }

  public function validateForm(array &$form, FormStateInterface $form_state): void {
    try {
      Ledger::open($form_state->getValues());
      Ledger::reference($form_state->getValue('reference'));
    }
    catch (\DomainException $e) {
      $form_state->setErrorByName('name', $e->getMessage());
    }
  }

  public function submitForm(array &$form, FormStateInterface $form_state): void {
    try {
      $id = $this->repository->create($form_state->getValues());
      $this->messenger()->addStatus($this->t('Fish batch registered.'));
      $form_state->setRedirect('evolve_aquaculture.detail', ['batch' => $id]);
    }
    catch (IntegrityConstraintViolationException) {
      $this->messenger()->addError($this->t('This animal asset already has a batch, or the record could not be registered.'));
      $form_state->setRebuild(TRUE);
    }
    catch (\DomainException $e) {
      $this->messenger()->addError($e->getMessage());
      $form_state->setRebuild(TRUE);
    }
  }

}
