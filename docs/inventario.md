# Inventário estático do PETSUS

5b371a7e8814d3cc394d14d375a334477356b51c

Arquivos Python, símbolos e seções de interface com linha de origem. Artefatos de tmp, planilhas, vídeos e relatórios não foram usados como dados.

## app.py

- L358 `clear_dashboard_filters`
- L408 group

## auth.py


## criar_gestor.py

- L10 `main`

## dashboard/__init__.py


## dashboard/charts.py

- L46 `semantic_color`
- L50 `chart_layout`
- L74 `empty_fig`
- L82 `_label`
- L86 `barh`
- L132 `distribution_bar`
- L142 `donut`
- L149 `monthly_line`
- L190 `top_group`

## dashboard/theme.py

- L12 `_contrast_color`
- L21 `apply_chart_appearance`

## dashboard/ui.py

- L87 `br_int`
- L93 `br_float`
- L99 `br_money`
- L108 `pct`
- L112 `fmt_periodo`
- L120 `section_title`
- L133 `_card_help`
- L139 `metric_card`
- L171 `insight_card`
- L183 `to_excel_bytes`
- L191 `multiselect_sidebar`
- L261 `mask_cpf`
- L275 `suppress_small_counts`
- L283 `safe_export_frame`
- L291 `display_columns`
- L294 `to_csv_bytes`
- L298 `citizen_glossary_expander`
- L316 `citizen_legal_contacts_card`
- L330 `transparency_footer`
- L369 `feedback_widget`
- L299 '📖 Glossário Cidadão — Entenda os termos do seu processo'
- L318 '🏛️ Onde buscar orientação e assistência jurídica'

## dashboard/views/__init__.py

- L37 `render_pages`

## dashboard/views/base_data.py

- L14 `_render_database`
- L30 `render_base_data`
- L15 'Base analítica protegida'

## dashboard/views/competence.py

- L23 `_render_responsibility_detail`
- L85 `_render_competency`
- L135 `render_competence`
- L25 'Responsabilidade indicada por processo'
- L129 'Responsabilidade administrativa e judicial'
- L108 'Referência temporal da simulação'
- L118 'Competência e incorporação à RENAME'

## dashboard/views/costs.py

- L18 `_render_costs`
- L44 `render_costs`
- L38 'Custo típico e dispersão por natureza'
- L28 'Evolução mensal do custo estimado'

## dashboard/views/demands.py

- L18 `_render_demands`
- L77 `render_demands`
- L24 'Como interpretar liminares, urgência e desfecho'
- L44 'Demandas por tipo e fase processual'
- L51 'Causas da judicialização e oportunidades de gestão'

## dashboard/views/geography.py

- L20 `_render_geography`
- L49 `render_geography`
- L45 'Tabela geográfica protegida'
- L29 'Municípios com dados publicáveis'

## dashboard/views/medications.py

- L21 `_render_medications`
- L93 `render_medications`
- L38 'Assistência farmacêutica e dispensação administrativa'
- L61 'Classificação e dispensação por medicamento'
- L84 'Estimativa de preço por administração'
- L68 'Como interpretar a classificação do medicamento'

## dashboard/views/overview.py

- L20 `_render_overview`
- L56 `render_overview`
- L33 'Como interpretar os resultados'
- L45 'Evolução mensal dos processos'

## dashboard/views/patients.py

- L21 `_render_patients`
- L65 `render_patients`
- L31 'Idade em intervalos de 10 anos'
- L47 'Perfil socioassistencial'
- L55 'Distribuição do custo acumulado por paciente'

## dashboard/views/prevention.py

- L20 `_render_prevention`
- L58 `render_prevention`
- L33 'Como o indicador é calculado e quais motivos são considerados'
- L41 'Oportunidades de prevenção por causa'
- L53 'Próximos passos para a gestão'

## dashboard/views/processes.py

- L22 `process_list`
- L35 `render_processes`
- L36 'Todos os processos'

## dashboard/views/progress.py

- L22 `_render_tracking`
- L153 `render_progress`
- L77 'Consultar um processo'
- L66 'Etapas judiciais no recorte'
- L71 'Cumprimento na rede de saúde'
- L117 'Decisão e comunicação'
- L123 'Prazo para cumprimento'
- L131 'Próxima ação'

## dashboard/views/shared.py

- L56 `mask_cpf`
- L61 `mask_personal_data`
- L69 `protected_aggregate`
- L93 `judgment_summary`
- L109 `_publishable_subset`
- L115 `_rate`
- L123 `_count`
- L127 `_cards`
- L133 `_plot`
- L138 `_table`
- L153 `_distribution`
- L163 `_ranking`
- L171 `tracking_bar`
- L188 `_medication_subset`
- L202 `_cost_definitions`
- L155 title
- L165 title

## petsus/__init__.py


## petsus/access.py

- L6 `AccessScopeError`
- L10 `restrict_data_for_user`

## petsus/auth/__init__.py


## petsus/auth/application.py

- L33 `_otp_digest`
- L37 `_new_registration_challenge`
- L44 `_new_password_reset_challenge`
- L61 `AuthStore`
- L686 `_candidate_cpf_column`
- L693 `_normalize_data_cpf`
- L703 `resolve_patient_for_registration`
- L729 `render_auth_gate`
- L1035 `_render_required_password_change`
- L1059 `_request_password_recovery`
- L1063 `_render_login`
- L1123 `logout`
- L62 `__init__`
- L69 `_connect`
- L74 `_load_or_create_pepper`
- L88 `_init_db`
- L142 `normalize_cpf`
- L146 `format_cpf`
- L153 `mask_cpf`
- L159 `_lookup_key`
- L163 `_birth_date_key`
- L169 `_hash_password`
- L173 `_verify_password`
- L177 `_row_to_user`
- L189 `_audit`
- L198 `record_auth_event`
- L205 `authenticate`
- L240 `_test_account_enabled`
- L247 `is_active_test_account`
- L252 `requires_second_factor`
- L259 `_restore_legacy_manager_email`
- L276 `get_active_user`
- L287 `_require_active_manager`
- L295 `login_email`
- L300 `start_login_challenge`
- L329 `cancel_login_challenge`
- L333 `verify_login_challenge`
- L363 `list_accounts`
- L375 `set_account_active`
- L392 `audit_events`
- L401 `create_user`
- L426 `create_user_with_password_hash`
- L498 `find_password_reset_account`
- L519 `update_password`
- L543 `find_account_by_cpf`
- L561 `update_account_by_manager`
- L624 `delete_account_by_manager`
- L666 `has_manager`
- L671 `bootstrap_manager_from_env`
- L895 `recovery_dialog`
- L1036 'Defina sua própria senha'
- L785 ['Entrar', 'Criar conta']
- L770 'Acesso para o workshop'

## petsus/auth/email.py

- L13 `setting`
- L23 `send_verification_code`
- L69 `smtp_configured`
- L74 `mfa_required`

## petsus/auth/models.py

- L8 `AuthUser`
- L18 `is_manager`

## petsus/auth/registration.py

- L13 `normalize_email`
- L17 `is_valid_email`
- L21 `otp_digest`
- L25 `new_registration_challenge`

## petsus/auth/security.py

- L7 `hash_password`
- L18 `verify_password`

## petsus/auth/testing.py

- L8 `test_mode_enabled`
- L12 `presentation_mode_enabled`
- L17 `presentation_user`
- L29 `bootstrap_test_accounts`

## petsus/config.py

- L40 `current_reference_date`
- L45 `salario_minimo_no_ano`

## petsus/dashboard/__init__.py


## petsus/dashboard/accessibility.py

- L13 `render_accessibility_controls`
- L90 `speech_summary`

## petsus/dashboard/app_services.py

- L19 `_cpf_digits`
- L28 `_format_cpf`
- L34 `_cpf_checksum_valid`
- L45 `_attach_full_cpf`
- L103 `load_data`
- L109 `_load_data_cached`

## petsus/dashboard/auth_ui.py

- L12 `render_auth_shell`
- L110 `render_auth_intro`

## petsus/dashboard/calendar_locale.py

- L89 `render_calendar_portuguese`

## petsus/dashboard/chat_ai.py

- L13 `ChatServiceError`
- L17 `redact_identifiers`
- L24 `generate_answer`

## petsus/dashboard/chatbot.py

- L13 `_normalize`
- L18 `answer_question`
- L48 `render_chatbot`
- L56 `send`

## petsus/dashboard/internal_management.py

- L16 `_acting_manager_id`
- L21 `_account_summary`
- L33 `_manager_create_form`
- L62 `_manager_edit_form`
- L89 `_patient_edit_form`
- L130 `_delete_account_form`
- L163 `_account_lookup`
- L198 `render_internal_management`
- L225 `_access_review`
- L263 `_audit_trail`
- L214 ['Adicionar gestor', 'Consultar por CPF', 'Revisar acessos', 'Auditoria']

## petsus/dashboard/manager_tour.py

- L75 `manager_tour_steps`

## petsus/dashboard/motion.py

- L47 `header_art`

## petsus/dashboard/navigation.py

- L34 `navigation_key`
- L57 `navigation_for`
- L64 `subtitle_for`

## petsus/dashboard/patient.py

- L27 `date_label`
- L31 `patient_guidance`
- L47 `simple_action`
- L62 `download_summary`
- L71 `court_status`
- L85 `health_status`
- L97 `status_cards`
- L116 `_render_records`
- L138 `_render_help`
- L152 `render_patient_page`

## petsus/dashboard/patient_timeline.py

- L32 `timeline_html`

## petsus/dashboard/patient_tour.py

- L11 `render_patient_tour`

## petsus/dashboard/patient_ui.py

- L36 `icon`
- L44 `set_text_size`
- L48 `toggle_contrast`
- L52 `render_display_controls`
- L64 `open_patient_help`
- L70 `open_patient_process`
- L75 `render_portal_styles`
- L253 `render_portal_sidebar`
- L270 `render_portal_navigation`
- L299 `_select_portal_page`
- L307 `render_portal_scroll_reset`
- L344 `render_portal_header`
- L372 `_manager_styles`

## petsus/dashboard/polish.py

- L5 `polish_styles`

## petsus/dashboard/support.py

- L48 `setting`
- L58 `data_metadata`
- L73 `render_data_freshness`
- L83 `render_contacts`
- L99 `local_timestamp`
- L106 `render_patient_faq`
- L125 `render_support_page`
- L134 tab_labels
- L85 'Precisa de ajuda?'
- L138 'Tutorial em vídeo'
- L149 'Relatar erro ou sugerir melhoria'
- L165 'Acompanhar relatos' if not user.is_manager else 'Relatos recebidos'
- L190 'Atualização e conferência'
- L218 'Fontes e limites'
- L224 'Sua experiência com a plataforma'
- L114 'Como ler as datas e os prazos?'
- L119 'Uma decisão favorável significa que meu atendimento já foi realizado?'
- L121 'Como aviso sobre uma informação incorreta ou um problema?'
- L170 f"#{item['id']} · {item['category']} · {item['status']}"

## petsus/dashboard/table_layout.py

- L8 `compact_column_config`

## petsus/dashboard/test_processes.py

- L9 `add_test_processes`

## petsus/dashboard/vlibras.py

- L10 `render_vlibras`

## petsus/dashboard/widget_styles.py

- L5 `widget_styles`

## petsus/data/__init__.py


## petsus/data/demo.py

- L18 `normalize_text`
- L22 `stable_int`
- L26 `stable_choice`
- L30 `extract_dcb`
- L111 `_coherent_demand`
- L152 `_reference`
- L159 `enrich_process_tracking`
- L266 `enrich_judicialization`
- L287 `enrich_petsus_fields`

## petsus/data/filters.py

- L10 `DashboardFilters`
- L20 `apply_filters`

## petsus/data/loader.py

- L10 `DataLoadError`
- L14 `load_process_data`

## petsus/data/metrics.py

- L6 `percentage`
- L10 `calculate_kpis`

## petsus/data/prevention.py


## petsus/governance.py

- L21 `GovernanceStore`
- L22 `__init__`
- L51 `_connect`
- L57 `_require_manager`
- L61 `submit_feedback`
- L81 `list_feedback`
- L93 `update_feedback`
- L108 `record_page_view`
- L122 `usage_summary`
- L131 `submit_sus`
- L143 `sus_summary`
- L149 `record_data_review`
- L167 `latest_data_review`

## petsus/reports/__init__.py


## petsus/reports/process_tracking_pdf.py

- L37 `_text`
- L44 `_paragraph`
- L48 `_date`
- L54 `_footer`
- L65 `_stage_table`
- L107 `build_process_tracking_pdf`

## tests/test_auth_email_verification.py

- L13 `test_email_normalization_and_validation`
- L19 `test_registration_code_is_six_digits_hashed_and_expires`
- L33 `test_database_migration_adds_email_and_enforces_uniqueness`
- L50 `test_password_recovery_requires_cpf_email_and_birth_date`
- L69 `test_manager_can_find_and_update_one_account_by_cpf`
- L97 `test_manager_update_cannot_change_an_account_using_wrong_role`
- L114 `test_manager_can_delete_patient_but_not_self`

## tests/test_auth_governance.py

- L12 `test_legacy_auth_alias_uses_canonical_implementation`
- L22 `make_accounts`
- L30 `test_password_recovery_opens_only_when_requested_and_does_not_reopen_on_login`
- L59 `test_temporary_password_must_change_and_old_sessions_are_invalidated`
- L75 `test_mfa_hashes_codes_is_single_use_and_survives_restarting_store`
- L89 `test_mfa_attempt_limit_expiration_and_revocation`
- L114 `test_access_review_is_minimal_and_patient_cannot_administer_access`
- L130 `test_recovery_cannot_override_later_access_changes`
- L138 `test_repeated_password_failures_are_limited_and_audited`
- L148 `test_legacy_managers_are_migrated_to_required_password_change`
- L158 `test_feedback_is_owned_and_only_managers_can_respond`
- L172 `test_sus_uses_standard_score_and_usage_is_anonymous`
- L192 `test_data_reviews_are_linked_to_file_hash_and_audited`
- L206 `test_auth_gate_blocks_dashboard_until_temporary_password_is_changed`
- L232 `test_auth_gate_requires_real_email_delivery_and_second_factor`
- L265 `test_enabling_mfa_invalidates_sessions_authenticated_with_password_only`
- L286 `test_login_has_header_accessibility_without_sidebar_and_keeps_input`
- L238 `send_email`

## tests/test_chat_ai.py

- L11 `settings`
- L15 `test_request_has_context_redacts_identifiers_and_keeps_key_in_header`
- L44 `test_errors_are_safe_and_actionable`
- L53 `test_missing_key_does_not_make_network_request`

## tests/test_chatbot.py

- L4 `test_patient_navigation_and_accented_questions`
- L10 `test_manager_receives_manager_navigation`
- L16 `test_unknown_question_does_not_invent_answer`
- L20 `test_contact_and_account_questions`

## tests/test_dashboard_feedback.py

- L7 `test_procedencia_keeps_partial_pending_and_agreement_out_of_numerator`
- L18 `test_processes_without_merit_judgment_do_not_display_zero_success_rate`
- L24 `_cohort`
- L32 `test_small_cells_use_distinct_people_instead_of_number_of_processes`
- L42 `test_aggregate_export_contains_no_patient_identifiers`
- L52 `test_cpf_masking_does_not_change_source`
- L60 `test_same_jurisdiction_keeps_color_across_charts_and_sort_orders`
- L68 `test_monthly_chart_has_no_overlapping_text_and_does_not_join_suppressed_months`
- L78 `test_rankings_apply_same_privacy_rule_to_costs_and_counts`
- L84 `test_age_distribution_preserves_chronological_order_instead_of_ranking_counts`
- L91 `test_single_month_uses_a_bar_without_suggesting_a_time_trend`
- L102 `test_responsibility_consultation_uses_selected_process_and_handles_missing_classification`
- L125 `test_responsibility_consultation_filters_processes_by_municipality`
- L149 `test_empty_distributions_on_same_page_have_distinct_stable_element_keys`

## tests/test_dashboard_responsiveness.py

- L7 `test_chart_layout_keeps_layout_responsive`
- L16 `test_horizontal_bar_uses_auto_margin_for_long_labels`
- L28 `test_bar_uses_fixed_semantic_colors`
- L52 `test_donut_legend_does_not_consume_horizontal_space`
- L62 `test_internal_management_is_available_only_to_managers`
- L70 `test_manager_specific_pages_hidden_from_patients`
- L79 `test_prevention_page_is_temporarily_hidden_from_navigation`
- L86 `test_dense_tracking_chart_reserves_space_for_every_multiline_label`
- L99 `test_dominant_annotation_does_not_take_space_reserved_for_category_labels`

## tests/test_dashboard_theme.py

- L8 `test_high_contrast_preserves_chart_values_order_labels_and_axis_range`
- L24 `test_map_uses_same_high_contrast_surface_without_changing_locations`
- L33 `test_regular_chart_has_brazilian_separators_and_transparent_surface`

## tests/test_data_services.py

- L15 `sample_data`
- L33 `test_filters_are_explicit_and_independent_from_streamlit`
- L46 `test_metrics_are_calculated_in_data_layer`
- L54 `test_procedencia_separates_full_and_partial_judgments`
- L70 `test_procedencia_is_unavailable_when_no_merit_judgment_exists`
- L80 `test_access_scope_is_applied_before_filters`
- L95 `test_mask_cpf_hides_malformed_values`
- L100 `test_safe_exports_remove_direct_patient_identifiers`
- L123 `test_small_counts_are_suppressed`
- L129 `test_future_deadline_is_not_marked_overdue`

## tests/test_demo_quality.py

- L11 `scenario`
- L26 `test_pending_outcome_has_no_success_rate_and_partial_has_own_denominator`
- L36 `test_clinical_categories_and_no_urgent_request_are_consistent`
- L51 `test_reference_date_is_independent_of_filing_date_filter`
- L62 `test_historical_salary_and_unknown_year_are_not_replaced_by_2026`
- L73 `test_chronology_deadlines_and_negative_outcomes_do_not_start_fulfillment`
- L92 `test_future_filing_is_rejected_instead_of_negative_elapsed`
- L101 `test_judicial_sphere_has_no_municipal_branch_and_matches_medicine_scenario`
- L112 `test_pending_spellings_are_normalized_before_metrics_and_patient_messages`

## tests/test_loader_quality.py

- L10 `source_frame`
- L19 `read`
- L39 `test_invalid_batch_is_rejected_with_count`
- L49 `test_duplicate_processes_are_rejected_even_after_trimming`
- L56 `test_success_does_not_mutate_original_frame`
- L71 `test_preparation_errors_have_data_load_contract`
- L79 `test_unreadable_workbook_has_actionable_error`
- L92 `test_real_xlsx_validates_without_data_loss`
- L60 `mutate_copy`
- L72 `broken`
- L83 `broken`

## tests/test_manager_email_recovery.py

- L7 `recovery`
- L19 `test_recovery_repairs_email_once_invalidates_old_sessions_and_still_requires_code`
- L43 `test_recovery_requires_explicit_private_configuration`
- L50 `test_wrong_password_does_not_repair_email`
- L56 `test_recovery_refuses_multiple_managers`
- L63 `test_recovery_refuses_email_owned_by_another_account`
- L70 `test_recovery_does_not_modify_patient_accounts`

## tests/test_patient_test_processes.py

- L6 `test_examples_are_varied_scoped_stable_and_do_not_mutate_source`
- L26 `test_empty_scope_remains_empty`

## tests/test_patient_timeline.py

- L5 `test_current_milestone_is_unique_and_other_states_are_distinct`
- L13 `test_health_not_started_does_not_mark_first_step_as_current`
- L20 `test_last_milestone_does_not_claim_treatment_has_ended_and_escapes_data`
- L28 `test_compact_track_keeps_current_and_nearest_steps`
- L35 `test_patient_action_prioritizes_legal_advice_and_continuous_treatment`

## tests/test_portal_feedback_integration.py

- L14 `portal_source`
- L27 `authenticated_app`
- L34 `navigate`
- L38 `navigation_labels`
- L42 `test_page_change_requests_one_scroll_reset`
- L71 `test_patient_portal_has_only_own_processes_and_no_analytics`
- L96 `test_feedback_is_registered_and_patient_can_track_own_report`
- L108 `test_state_and_municipality_filters_in_process_list`
- L128 `test_every_manager_page_renders_and_empty_results_are_handled`
- L156 `test_patient_missing_from_source_can_still_logout_and_report`
- L169 `test_report_shortcut_opens_help_with_the_selected_patient_process`
- L180 `test_patient_header_accessibility_controls_change_preferences`

## tests/test_prevention.py

- L7 `test_administrative_delay_is_generated_and_flagged_with_an_action`
- L14 `prevention_app`
- L27 `test_prevention_shows_filtered_denominators_coverage_and_administrative_actions`
- L45 `test_prevention_distinguishes_no_candidates_from_protected_candidates`

## tests/test_process_list.py

- L6 `test_process_list_keeps_latest_record_and_searches_without_accents`

## tests/test_streamlit_configuration.py

- L10 `test_streamlit_configuration_is_valid_and_keeps_light_portal_theme`
- L19 `test_cloud_installs_the_same_streamlit_version_used_for_validation`

## tests/test_test_accounts.py

- L10 `test_setup`
- L27 `test_only_marked_test_accounts_skip_mfa_and_still_require_correct_password`
- L47 `test_workshop_one_click_login_and_disable`
- L75 `test_test_login_does_not_send_email_and_session_is_blocked_when_disabled`
- L103 `test_bootstrap_does_not_convert_existing_accounts_or_reset_test_passwords`
- L112 `test_bootstrap_is_idempotent_and_does_not_overwrite_password_or_patient`
- L123 `test_disabled_mode_blocks_test_accounts_even_when_global_mfa_is_not_required`
- L133 `test_test_creation_requires_private_authorization_and_a_free_patient`
- L143 `test_test_manager_does_not_remove_protection_of_last_regular_manager`
- L78 `refuse_email`

## tests/test_vlibras.py

- L8 `test_vlibras_targets_app_document_and_guards_reruns`
- L20 `test_vlibras_is_loaded_before_authentication`
- L34 `test_portuguese_localization_covers_streamlit_widget_labels`
- L48 `test_portal_navigation_does_not_keep_user_scroll_locked`
