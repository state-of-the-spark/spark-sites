<?php
// Fire the Gravity Forms hook. ?status=active|spam|trash passes an entry in that status; no status = empty entry.
$entry = isset($_GET['status']) ? array('id' => 1, 'status' => sanitize_key($_GET['status'])) : array();
do_action('gform_after_submission', $entry, array()); echo "fired";
