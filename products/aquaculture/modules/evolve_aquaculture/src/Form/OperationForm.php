<?php

declare(strict_types=1);

namespace Drupal\evolve_aquaculture\Form;

use Drupal\Core\Form\FormBase;
use Drupal\Core\Form\FormStateInterface;
use Drupal\evolve_aquaculture\BatchRepository;
use Drupal\evolve_aquaculture\Ledger;
use Symfony\Component\DependencyInjection\ContainerInterface;
use Symfony\Component\HttpKernel\Exception\AccessDeniedHttpException;

/**
 * Record batch operations through Drupal's CSRF-protected Form API.
 *
 * SPDX-License-Identifier: GPL-2.0-or-later
 */
final class OperationForm extends FormBase {

  public function __construct(private readonly BatchRepository $repository) {}

  public static function create(ContainerInterface $container) {
    return new static($container->get('evolve_aquaculture.repository'));
  }

  public function getFormId(): string {
    return 'evolve_aquaculture_record_operation';
  }

  public function buildForm(array $form, FormStateInterface $form_state, $batch = NULL): array {
    $id = Ledger::integer($batch, 'Batch ID', 1, 2147483647);
    $row = $this->repository->get($id);
    if (!$this->repository->canRecord($row)) {
      throw new AccessDeniedHttpException();
    }
    $form_state->set('batch_id', $id);
    $form['batch'] = ['#plain_text' => $row['name'] . ' — ' . $row['live_count'] . ' live fish'];
    $form['revision'] = ['#type' => 'hidden', '#default_value' => (string) $row['revision']];
    $form['operation'] = ['#type' => 'select', '#title' => $this->t('Operation'), '#options' => [
      'feed' => 'Feeding', 'sample' => 'Growth / weight sample', 'mortality' => 'Mortality',
      'water' => 'Water quality', 'harvest' => 'Harvest / sales value',
    ], '#required' => TRUE];
    $form['reference'] = ['#type' => 'textfield', '#title' => $this->t('Evidence reference'), '#required' => TRUE, '#maxlength' => 140];
    // Visibility is a convenience only. Ledger validates all applicable fields
    // independently on the server; irrelevant submitted fields are discarded.
    $selectors = ':input[name="operation"]';
    $fields = [
      'weight_kg' => ['Feed or removed biomass (kg)', ['feed', 'mortality', 'harvest']],
      'amount_ngn' => ['Feed cost or recorded harvest value (NGN; enter 0 if none)', ['feed', 'harvest']],
      'sample_count' => ['Number of fish sampled', ['sample']],
      'average_g' => ['Mean sampled fish weight (whole grams)', ['sample']],
      'removed_count' => ['Number of fish removed', ['mortality', 'harvest']],
      'do' => ['Dissolved oxygen (mg/L)', ['water']],
      'ph' => ['pH', ['water']],
      'tan' => ['Total ammonia nitrogen (mg/L)', ['water']],
      'temp' => ['Water temperature (°C)', ['water']],
    ];
    foreach ($fields as $key => [$label, $actions]) {
      $visible = [];
      foreach ($actions as $action) {
        $visible[] = [$selectors => ['value' => $action]];
      }
      $form[$key] = ['#type' => 'textfield', '#title' => $this->t($label), '#maxlength' => 16,
        '#states' => ['visible' => $visible]];
    }
    $form['actions'] = ['#type' => 'actions', 'submit' => ['#type' => 'submit', '#value' => $this->t('Record operation')]];
    return $form;
  }

  public function validateForm(array &$form, FormStateInterface $form_state): void {
    $row = $this->repository->get((int) $form_state->get('batch_id'));
    if (!$this->repository->canRecord($row)) {
      throw new AccessDeniedHttpException();
    }
    try {
      $revision = Ledger::integer($form_state->getValue('revision'), 'Revision', 0, 2147483646);
      if ($revision !== (int) $row['revision']) {
        throw new \DomainException('Batch changed. Reload before recording another operation.');
      }
      Ledger::reference($form_state->getValue('reference'));
      Ledger::apply($row, (string) $form_state->getValue('operation'), $form_state->getValues(), \Drupal::time()->getCurrentTime());
    }
    catch (\DomainException $e) {
      $form_state->setErrorByName('operation', $e->getMessage());
    }
  }

  public function submitForm(array &$form, FormStateInterface $form_state): void {
    $id = (int) $form_state->get('batch_id');
    try {
      $this->repository->record($id, (int) $form_state->getValue('revision'), (string) $form_state->getValue('operation'), $form_state->getValues());
      $this->messenger()->addStatus($this->t('Operation recorded.'));
    }
    catch (\DomainException $e) {
      $this->messenger()->addError($e->getMessage());
    }
    $form_state->setRedirect('evolve_aquaculture.detail', ['batch' => $id]);
  }

}
