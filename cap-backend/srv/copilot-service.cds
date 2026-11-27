using { sap.cleancore as db } from '../db/schema';

service CopilotService @(path: '/copilot') {
  entity CodeScans  as projection on db.CodeScans;
  entity Violations as projection on db.Violations;

  action analyzeAbap(fileName: String, code: LargeString) returns CodeScans;
}