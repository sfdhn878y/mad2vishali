

<template>
    <RouterView />
</template>

<script>
import { RouterView } from 'vue-router'

export default {
    name: 'App',

    components: {
        RouterView
    }
}
</script>

<style>
/* Basics */

*, *::before, *::after { box-sizing: border-box; }
body { line-height: 1.5; font-size: 16px; }
h1, h2, h3, h4, h5, h6 { margin: 0 0 8px; font-weight: 600; line-height: 1.2; }
h1 { font-size: 40px; }
h2 { font-size: 32px; }
h3 { font-size: 28px; }
h4 { font-size: 24px; }
h5 { font-size: 20px; }
h6 { font-size: 16px; }
p { margin: 0 0 16px; }
ul, ol { margin: 0 0 16px; padding-left: 32px; }
hr { border: 0; border-top: 1px solid #dee2e6; margin: 16px 0; }
a { color: #2563eb; }
label { display: inline-block; }
button, input, select, textarea { font: inherit; }
button { cursor: pointer; }
button:disabled { cursor: default; }
fieldset { min-width: 0; margin: 0; padding: 0; border: 0; }
table { border-collapse: collapse; }
th { text-align: left; }
img, svg { vertical-align: middle; }
small, .small { font-size: 14px; }

/* Layout */

.container-fluid { width: 100%; padding: 0 12px; }
.row { display: flex; flex-wrap: wrap; margin: calc(-1 * var(--gy, 0px)) -12px 0; }
.row > * { width: 100%; max-width: 100%; flex-shrink: 0; padding: 0 12px; margin-top: var(--gy, 0px); }
.g-2 { --gy: 8px; }
.g-3 { --gy: 16px; }
.g-4 { --gy: 24px; }
.d-none { display: none; }
.d-block { display: block; }
.d-flex { display: flex; }
.flex-column { flex-direction: column; }
.flex-wrap { flex-wrap: wrap; }
.flex-grow-1 { flex-grow: 1; }
.flex-md-row { flex-direction: row; }
.d-lg-flex { display: flex; }
.d-lg-none { display: none; }
.align-items-start { align-items: flex-start; }
.align-items-center { align-items: center; }
.align-items-end { align-items: flex-end; }
.align-self-center { align-self: center; }
.justify-content-center { justify-content: center; }
.justify-content-between { justify-content: space-between; }
.justify-content-end { justify-content: flex-end; }
.h-100 { height: 100%; }
.w-100 { width: 100%; }
.w-auto { width: auto; }
.min-vh-100 { min-height: 100vh; }
.mx-auto { margin-left: auto; margin-right: auto; }
.mt-auto { margin-top: auto; }

.row > .col-2 { width: 16.666%; }
.row > .col-3 { width: 25%; }
.row > .col-4 { width: 33.333%; }
.row > .col-5 { width: 41.666%; }
.row > .col-6 { width: 50%; }
.row > .col-7 { width: 58.333%; }
.row > .col-8 { width: 66.666%; }
.row > .col-12 { width: 100%; }
.row > .col-sm-2 { width: 16.666%; }
.row > .col-sm-3 { width: 25%; }
.row > .col-sm-4 { width: 33.333%; }
.row > .col-sm-5 { width: 41.666%; }
.row > .col-sm-6 { width: 50%; }
.row > .col-sm-7 { width: 58.333%; }
.row > .col-sm-8 { width: 66.666%; }
.row > .col-sm-12 { width: 100%; }
.row > .col-md-2 { width: 16.666%; }
.row > .col-md-3 { width: 25%; }
.row > .col-md-4 { width: 33.333%; }
.row > .col-md-5 { width: 41.666%; }
.row > .col-md-6 { width: 50%; }
.row > .col-md-7 { width: 58.333%; }
.row > .col-md-8 { width: 66.666%; }
.row > .col-md-12 { width: 100%; }
.row > .col-lg-2 { width: 16.666%; }
.row > .col-lg-3 { width: 25%; }
.row > .col-lg-4 { width: 33.333%; }
.row > .col-lg-5 { width: 41.666%; }
.row > .col-lg-6 { width: 50%; }
.row > .col-lg-7 { width: 58.333%; }
.row > .col-lg-8 { width: 66.666%; }
.row > .col-lg-12 { width: 100%; }
.row > .col-xl-2 { width: 16.666%; }
.row > .col-xl-3 { width: 25%; }
.row > .col-xl-4 { width: 33.333%; }
.row > .col-xl-5 { width: 41.666%; }
.row > .col-xl-6 { width: 50%; }
.row > .col-xl-7 { width: 58.333%; }
.row > .col-xl-8 { width: 66.666%; }
.row > .col-xl-12 { width: 100%; }

/* Spacing */

.gap-0 { gap: 0; }
.p-0 { padding: 0; }
.px-0 { padding-left: 0; padding-right: 0; }
.py-0 { padding-top: 0; padding-bottom: 0; }
.my-0 { margin-top: 0; margin-bottom: 0; }
.mt-0 { margin-top: 0; }
.mb-0 { margin-bottom: 0; }
.ms-0 { margin-left: 0; }
.me-0 { margin-right: 0; }
.gap-1 { gap: 4px; }
.p-1 { padding: 4px; }
.px-1 { padding-left: 4px; padding-right: 4px; }
.py-1 { padding-top: 4px; padding-bottom: 4px; }
.my-1 { margin-top: 4px; margin-bottom: 4px; }
.mt-1 { margin-top: 4px; }
.mb-1 { margin-bottom: 4px; }
.ms-1 { margin-left: 4px; }
.me-1 { margin-right: 4px; }
.gap-2 { gap: 8px; }
.p-2 { padding: 8px; }
.px-2 { padding-left: 8px; padding-right: 8px; }
.py-2 { padding-top: 8px; padding-bottom: 8px; }
.my-2 { margin-top: 8px; margin-bottom: 8px; }
.mt-2 { margin-top: 8px; }
.mb-2 { margin-bottom: 8px; }
.ms-2 { margin-left: 8px; }
.me-2 { margin-right: 8px; }
.gap-3 { gap: 16px; }
.p-3 { padding: 16px; }
.px-3 { padding-left: 16px; padding-right: 16px; }
.py-3 { padding-top: 16px; padding-bottom: 16px; }
.my-3 { margin-top: 16px; margin-bottom: 16px; }
.mt-3 { margin-top: 16px; }
.mb-3 { margin-bottom: 16px; }
.ms-3 { margin-left: 16px; }
.me-3 { margin-right: 16px; }
.gap-4 { gap: 24px; }
.p-4 { padding: 24px; }
.px-4 { padding-left: 24px; padding-right: 24px; }
.py-4 { padding-top: 24px; padding-bottom: 24px; }
.my-4 { margin-top: 24px; margin-bottom: 24px; }
.mt-4 { margin-top: 24px; }
.mb-4 { margin-bottom: 24px; }
.ms-4 { margin-left: 24px; }
.me-4 { margin-right: 24px; }
.gap-5 { gap: 48px; }
.p-5 { padding: 48px; }
.px-5 { padding-left: 48px; padding-right: 48px; }
.py-5 { padding-top: 48px; padding-bottom: 48px; }
.my-5 { margin-top: 48px; margin-bottom: 48px; }
.mt-5 { margin-top: 48px; }
.mb-5 { margin-bottom: 48px; }
.ms-5 { margin-left: 48px; }
.me-5 { margin-right: 48px; }

/* Text */

.text-center { text-align: center; }
.text-end { text-align: right; }
.text-capitalize { text-transform: capitalize; }
.text-decoration-none { text-decoration: none; }
.text-muted { color: #6b7280; }
.text-white { color: #ffffff; }
.text-white-50 { color: rgba(255, 255, 255, 0.5); }
.fw-bold { font-weight: 700; }
.fw-semibold { font-weight: 600; }
.display-3 { font-size: 56px; font-weight: 300; }

/* Boxes */

.border { border: 1px solid #dee2e6; }
.rounded { border-radius: 6px; }
.rounded-circle { border-radius: 50%; }
.bg-white { background-color: #ffffff; }
.card { display: flex; flex-direction: column; min-width: 0; background: #ffffff; border: 1px solid #dee2e6; border-radius: 6px; }
.card-body { flex: 1 1 auto; padding: 16px; }

/* Forms */

.form-label { margin-bottom: 8px; }
.form-control, .form-select { display: block; width: 100%; padding: 6px 12px; line-height: 1.5; color: #212529; background-color: #ffffff; border: 1px solid #ced4da; border-radius: 6px; }
.form-control:disabled, .form-select:disabled, .form-control[readonly] { background-color: #e9ecef; }
.form-check { padding-left: 24px; }
.form-check-input { float: left; margin: 5px 0 0 -24px; width: 16px; height: 16px; }

/* Buttons */

.btn { display: inline-block; padding: 6px 12px; line-height: 1.5; text-align: center; text-decoration: none; background: transparent; border: 1px solid transparent; border-radius: 6px; color: #212529; cursor: pointer; }
.btn-sm { padding: 4px 8px; font-size: 14px; border-radius: 4px; }
.btn:disabled { opacity: 0.65; cursor: default; }
.btn-close { width: 24px; height: 24px; padding: 0; border: 0; background: transparent; font-size: 22px; line-height: 1; }
.btn-close::before { content: "\00d7"; }
.alert .btn-close { float: right; }

/* Alerts and badges */

.alert { padding: 16px; margin-bottom: 16px; border: 1px solid transparent; border-radius: 6px; }
.alert-heading { color: inherit; }
.badge { display: inline-block; padding: 4px 8px; font-size: 12px; font-weight: 700; line-height: 1; white-space: nowrap; border-radius: 6px; color: #ffffff; }

/* Tables */

.table { width: 100%; margin-bottom: 16px; }
.table th, .table td { padding: 8px; border-bottom: 1px solid #dee2e6; }
.table-bordered th, .table-bordered td { border: 1px solid #dee2e6; }
.table-light, .table-light th { background-color: #f8f9fa; color: #212529; }
.table-responsive { overflow-x: auto; }
.align-middle th, .align-middle td { vertical-align: middle; }

/* Progress bar */

.progress { display: flex; height: 16px; overflow: hidden; font-size: 12px; background-color: #e9ecef; border-radius: 6px; }
.progress-bar { display: flex; flex-direction: column; justify-content: center; text-align: center; color: #ffffff; background-color: #2563eb; }

/* Navigation */

.nav { display: flex; flex-wrap: wrap; margin: 0; padding: 0; list-style: none; }
.nav-link { display: block; padding: 8px 16px; text-decoration: none; }
.navbar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; padding: 8px 16px; }

/* Modal windows */

.modal { position: fixed; top: 0; left: 0; z-index: 1055; display: none; width: 100%; height: 100%; overflow-y: auto; background: rgba(0, 0, 0, 0.5); }
.modal.d-block { display: block; }
.modal-dialog { width: 500px; max-width: calc(100% - 16px); margin: 28px auto; }
.modal-lg { width: 800px; }
.modal-xl { width: 1140px; }
.modal-dialog-centered { display: flex; align-items: center; min-height: calc(100% - 56px); }
.modal-content { display: flex; flex-direction: column; width: 100%; background: #ffffff; border-radius: 8px; }
.modal-dialog-scrollable .modal-content { max-height: calc(100vh - 56px); overflow: hidden; }
.modal-dialog-scrollable .modal-body { overflow-y: auto; }
.modal-header { display: flex; align-items: center; justify-content: space-between; padding: 16px; border-bottom: 1px solid #dee2e6; }
.modal-title { margin: 0; }
.modal-body { flex: 1 1 auto; padding: 16px; }
.modal-footer { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 8px; padding: 12px 16px; border-top: 1px solid #dee2e6; }

/* Colours */

.text-primary { color: #2563eb; }
.bg-primary { background-color: #2563eb; color: #ffffff; }
.btn-primary { background-color: #2563eb; border-color: #2563eb; color: #ffffff; }
.btn-outline-primary { border-color: #2563eb; color: #2563eb; }
.alert-primary { background-color: #dbeafe; border-color: #dbeafe; color: #1e40af; }
.text-secondary { color: #6c757d; }
.bg-secondary { background-color: #6c757d; color: #ffffff; }
.btn-secondary { background-color: #6c757d; border-color: #6c757d; color: #ffffff; }
.btn-outline-secondary { border-color: #6c757d; color: #6c757d; }
.alert-secondary { background-color: #e2e3e5; border-color: #e2e3e5; color: #41464b; }
.text-success { color: #198754; }
.bg-success { background-color: #198754; color: #ffffff; }
.btn-success { background-color: #198754; border-color: #198754; color: #ffffff; }
.btn-outline-success { border-color: #198754; color: #198754; }
.alert-success { background-color: #d1e7dd; border-color: #d1e7dd; color: #0f5132; }
.text-danger { color: #dc3545; }
.bg-danger { background-color: #dc3545; color: #ffffff; }
.btn-danger { background-color: #dc3545; border-color: #dc3545; color: #ffffff; }
.btn-outline-danger { border-color: #dc3545; color: #dc3545; }
.alert-danger { background-color: #f8d7da; border-color: #f8d7da; color: #842029; }
.text-warning { color: #ffc107; }
.bg-warning { background-color: #ffc107; color: #212529; }
.btn-warning { background-color: #ffc107; border-color: #ffc107; color: #212529; }
.btn-outline-warning { border-color: #ffc107; color: #ffc107; }
.alert-warning { background-color: #fff3cd; border-color: #fff3cd; color: #664d03; }
.text-info { color: #0dcaf0; }
.bg-info { background-color: #0dcaf0; color: #212529; }
.btn-info { background-color: #0dcaf0; border-color: #0dcaf0; color: #212529; }
.btn-outline-info { border-color: #0dcaf0; color: #0dcaf0; }
.alert-info { background-color: #cff4fc; border-color: #cff4fc; color: #055160; }
.text-light { color: #f8f9fa; }
.bg-light { background-color: #f8f9fa; color: #212529; }
.btn-light { background-color: #f8f9fa; border-color: #f8f9fa; color: #212529; }
.btn-outline-light { border-color: #f8f9fa; color: #f8f9fa; }
.alert-light { background-color: #fefefe; border-color: #fefefe; color: #636464; }
.text-dark { color: #212529; }
.bg-dark { background-color: #212529; color: #ffffff; }
.btn-dark { background-color: #212529; border-color: #212529; color: #ffffff; }
.btn-outline-dark { border-color: #212529; color: #212529; }
.alert-dark { background-color: #ced4da; border-color: #ced4da; color: #212529; }

/* ==============================
   GradeX Global Theme
   ============================== */

:root {
    --gradex-primary: #142c4c;
    --gradex-secondary: #1c3759;
    --gradex-accent: #2563eb;
    --gradex-background: #f3f5f9;
    --gradex-white: #ffffff;
    --gradex-text: #1f2937;
    --gradex-muted: #6b7280;
    --gradex-success: #198754;
    --gradex-warning: #ffc107;
    --gradex-danger: #dc3545;
}

/* Global Styles */

body {
    margin: 0;
    font-family: Arial, Helvetica, sans-serif;
    background-color: var(--gradex-background);
    color: var(--gradex-text);
}

#app {
    min-height: 100vh;
}

/* GradeX Branding */

.gradex-brand {
    font-size: 28px;
    font-weight: 700;
    letter-spacing: 1px;
}

/* Navbar */

.gradex-navbar {
    background-color: var(--gradex-primary);
    color: var(--gradex-white);
}

/* Sidebar */

.gradex-sidebar {
    background-color: var(--gradex-secondary);
    color: var(--gradex-white);
    min-height: 100vh;
    width: 240px;
}

.gradex-sidebar .nav-link {
    color: #dbe4ef;
    padding: 12px 18px;
    border-radius: 6px;
    margin: 4px 8px;
}

.gradex-sidebar .nav-link.router-link-active {
    background-color: #365b87;
    color: var(--gradex-white);
}

/* Main Content */

.gradex-content {
    padding: 24px;
    flex: 1;
    min-width: 0;
}

/* Page Heading */

.gradex-page-title {
    font-size: 26px;
    font-weight: 600;
    color: var(--gradex-primary);
    margin-bottom: 20px;
}

/* Cards */

.gradex-card {
    background-color: var(--gradex-white);
    border: none;
    border-radius: 12px;
    box-shadow: 0 3px 12px rgba(0, 0, 0, 0.06);
}

/* Primary Button */

.btn-gradex {
    background-color: var(--gradex-primary);
    border-color: var(--gradex-primary);
    color: var(--gradex-white);
}

.btn-gradex:focus {
    background-color: var(--gradex-secondary);
    border-color: var(--gradex-secondary);
    color: var(--gradex-white);
}

/* Authentication Pages */

.gradex-auth-page {
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
}

.gradex-auth-card {
    width: 100%;
    max-width: 450px;
    padding: 32px;
}

/* Tables */

.gradex-table th {
    background-color: var(--gradex-primary);
    color: var(--gradex-white);
    font-weight: 500;
}

.gradex-table td {
    vertical-align: middle;
}

</style>
