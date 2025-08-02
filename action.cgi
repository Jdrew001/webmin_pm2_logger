#!/usr/bin/perl
use strict;
use warnings;
use WebminCore;

&init_config();

# Get parameters
my $action = $ENV{'QUERY_STRING'} || '';
my ($act, $id) = split('&', $action);
$act =~ s/action=//;
$id =~ s/id=//;

&ui_print_header(undef, "PM2 Action Result", "", undef, 1, 1);

my $result = "";
my $status = "success";

if ($act eq 'restart') {
    if ($id eq 'all') {
        $result = `pm2 restart all 2>&1`;
        print &ui_subheading("Restarting all PM2 processes...");
    } else {
        $result = `pm2 restart $id 2>&1`;
        print &ui_subheading("Restarting process $id...");
    }
} elsif ($act eq 'start') {
    if ($id eq 'all') {
        $result = `pm2 start all 2>&1`;
        print &ui_subheading("Starting all PM2 processes...");
    } else {
        $result = `pm2 start $id 2>&1`;
        print &ui_subheading("Starting process $id...");
    }
} elsif ($act eq 'stop') {
    if ($id eq 'all') {
        $result = `pm2 stop all 2>&1`;
        print &ui_subheading("Stopping all PM2 processes...");
    } else {
        $result = `pm2 stop $id 2>&1`;
        print &ui_subheading("Stopping process $id...");
    }
} elsif ($act eq 'reload') {
    if ($id eq 'all') {
        $result = `pm2 reload all 2>&1`;
        print &ui_subheading("Reloading all PM2 processes...");
    } else {
        $result = `pm2 reload $id 2>&1`;
        print &ui_subheading("Reloading process $id...");
    }
} elsif ($act eq 'delete') {
    $result = `pm2 delete $id 2>&1`;
    print &ui_subheading("Deleting process $id...");
} else {
    print &ui_subheading("Error: Invalid action: $act");
    $status = "error";
}

if ($result =~ /error|Error|ERROR/ && $status eq "success") {
    $status = "error";
    print "<div class='alert alert-danger'>";
} else {
    print "<div class='alert alert-success'>";
}

print &ui_textarea("result", $result, 10, 80, undef, 1);
print "</div>";

print &ui_buttons_start();
print &ui_buttons_row([ "<a href='index.cgi'>Return to PM2 Manager</a>" ]);
print &ui_buttons_end();

&ui_print_footer("", "Return to module index");
