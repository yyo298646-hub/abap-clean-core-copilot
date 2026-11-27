const cds = require('@sap/cds');

module.exports = cds.service.impl(async function () {
  const { CodeScans } = this.entities;

  this.on('analyzeAbap', async (req) => {
    const { fileName, code } = req.data;

    const aiResponse = await fetch('http://127.0.0.1:8000/remediate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ fileName, code })
    });

    if (!aiResponse.ok) {
      req.error(502, 'AI Engine failed to analyze ABAP code.');
    }

    const aiData = await aiResponse.json();
    const scanId = cds.utils.uuid();

    const violations = (aiData.violations || []).map((v) => ({
      ID: cds.utils.uuid(),
      lineNumber: v.lineNumber || 1,
      severity: v.severity || 'Medium',
      cleanCoreTier: v.cleanCoreTier || 'Tier 3',
      ruleViolated: v.ruleViolated || 'Clean Core Violation',
      suggestion: v.suggestion || ''
    }));

    const newScan = {
      ID: scanId,
      fileName,
      legacyCode: code,
      refactoredCode: aiData.refactoredCode || '',
      unitTestCode: aiData.unitTestCode || '',
      complianceScore: aiData.complianceScore ?? 0,
      status: 'Completed',
      violations
    };

    await INSERT.into(CodeScans).entries(newScan);
    return await SELECT.one.from(CodeScans).where({ ID: scanId });
  });
});