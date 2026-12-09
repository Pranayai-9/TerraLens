import test from 'node:test';
import assert from 'node:assert/strict';
import { classifyCompoundRisk, classifyRiskScore, isValidHazardLayer } from './riskUtils.ts';

test('classifyRiskScore maps 0-100 thresholds consistently with backend', () => {
  assert.equal(classifyRiskScore(10).category, 'Lower');
  assert.equal(classifyRiskScore(25).category, 'Moderate');
  assert.equal(classifyRiskScore(50).category, 'Moderate-High');
  assert.equal(classifyRiskScore(75).category, 'High');
});

test('classifyCompoundRisk identifies dual and single-hazard hotspots', () => {
  assert.equal(classifyCompoundRisk(60, 55), 'Compound High Risk');
  assert.equal(classifyCompoundRisk(60, 30), 'Flood-Dominant');
  assert.equal(classifyCompoundRisk(30, 65), 'Heat-Dominant');
  assert.equal(classifyCompoundRisk(20, 40), 'Lower Combined Risk');
});

test('isValidHazardLayer validates known layer keys', () => {
  assert.equal(isValidHazardLayer('flood_R'), true);
  assert.equal(isValidHazardLayer('compound'), true);
  assert.equal(isValidHazardLayer('invalid_layer'), false);
});
