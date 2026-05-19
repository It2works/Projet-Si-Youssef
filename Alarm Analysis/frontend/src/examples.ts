export const EXAMPLES: Record<string, { label: string; body: unknown }> = {
  analyze: {
    label: "Single alarm",
    body: {
      variable_name: "FP_ALM_GEN_DB222_DD0",
      bit_number: 3,
      additional_context: "Recurring during night shift",
      value: "1",
      operator_notes: "Observed temperature spike before trigger",
    },
  },
  batch: {
    label: "Batch (3 alarms)",
    body: {
      batch_id: "BATCH-2026-001",
      analysis_mode: "correlated",
      alarms: [
        {
          variable_name: "FP_ALM_GEN_DB222_DD0",
          bit_number: 3,
          additional_context: "Voltage drop",
        },
        {
          variable_name: "FP_ALM_TRF_DB210_DD2",
          bit_number: 5,
          additional_context: "Transformer overheating",
        },
        {
          variable_name: "FP_ALM_SST_DB201_DD1",
          bit_number: 0,
          additional_context: "Substation breaker tripped",
        },
      ],
    },
  },
  stream: {
    label: "Stream alarm",
    body: {
      variable_name: "FP_ALM_GEN_DB222_DD0",
      bit_number: 3,
      timestamp: new Date().toISOString(),
      value: "1",
      stream_id: "live-line-1",
      sequence_number: 142,
    },
  },
};
