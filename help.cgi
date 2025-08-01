#!/usr/bin/perl
# help.cgi
# Show help for PM2 manager module

require './pm2-lib.pl';
&ui_print_header(undef, "PM2 Manager Help", "");

print "<h2>PM2 Process Manager Help</h2>";
print "<p>This module allows you to manage PM2 processes through the Webmin interface.</p>";

print "<h3>Features:</h3>";
print "<ul>";
print "<li><strong>Process Management:</strong> Start, stop, restart, and delete PM2 processes</li>";
print "<li><strong>Log Viewing:</strong> View real-time logs for individual processes or all processes</li>";
print "<li><strong>System Monitoring:</strong> Monitor CPU, memory usage, and system statistics</li>";
print "<li><strong>Bulk Operations:</strong> Perform actions on all processes at once</li>";
print "</ul>";

print "<h3>Requirements:</h3>";
print "<ul>";
print "<li>PM2 must be installed and accessible from the command line</li>";
print "<li>Node.js runtime environment</li>";
print "</ul>";

print "<h3>Usage:</h3>";
print "<p>Navigate to <strong>System → PM2 Process Manager</strong> to access the main interface.</p>";

&ui_print_footer("/", "Webmin Index");
