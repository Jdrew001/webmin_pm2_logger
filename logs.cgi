#!/usr/bin/perl
use strict;
use warnings;
use WebminCore;

&init_config();

# Get parameters
my $query = $ENV{'QUERY_STRING'} || '';
my ($id_param, $name_param, $lines_param, $error_param) = split('&', $query);
$id_param =~ s/id=//;
$name_param =~ s/name=//;
$lines_param =~ s/lines=// if $lines_param;
$error_param =~ s/error=// if $error_param;

my $id = $id_param || '';
my $name = $name_param || '';
my $lines = $lines_param || '100';
my $show_error = $error_param || '0';

my $title = "PM2 Logs";
if ($name ne 'all') {
    $title .= " - $name (ID: $id)";
} else {
    $title .= " - All Processes";
}

&ui_print_header(undef, $title, "", undef, 1, 1);

# Navigation and controls
print &ui_buttons_start();
print &ui_buttons_row([
    "<a href='index.cgi'>← Back to PM2 Manager</a>",
    "<a href='javascript:location.reload()'>Refresh</a>",
    "<a href='monitor.cgi'>Real-time Monitor</a>"
]);
print &ui_buttons_end();

# Controls form
print &ui_subheading("Log Controls");
print &ui_form_start("logs.cgi", "get");
print &ui_hidden("id", $id);
print &ui_hidden("name", $name);

print &ui_table_start("Log Options", undef, 2);
print &ui_table_row("Lines to show:", 
    &ui_select("lines", $lines, [
        ["50", "50"], ["100", "100"], ["200", "200"], 
        ["500", "500"], ["1000", "1000"]
    ]));
print &ui_table_row("Show error logs only:", 
    &ui_checkbox("error", "1", "", $show_error eq '1'));
print &ui_table_end();

print &ui_form_end([[ "submit", "Update View" ]]);

print &ui_subheading("Log Output");

my $log_output = "";

if ($id eq 'all') {
    # Show logs for all processes
    if ($show_error eq '1') {
        $log_output = `pm2 logs --err --lines $lines --nostream 2>/dev/null`;
    } else {
        $log_output = `pm2 logs --lines $lines --nostream 2>/dev/null`;
    }
} else {
    # Show logs for specific process
    if ($show_error eq '1') {
        $log_output = `pm2 logs $id --err --lines $lines --nostream 2>/dev/null`;
    } else {
        $log_output = `pm2 logs $id --lines $lines --nostream 2>/dev/null`;
    }
}

if ($log_output) {
    # Process and colorize the log output
    my @log_lines = split(/\n/, $log_output);
    my $processed_output = "";
    
    foreach my $line (@log_lines) {
        # Escape HTML characters
        $line =~ s/&/&amp;/g;
        $line =~ s/</&lt;/g;
        $line =~ s/>/&gt;/g;
        
        # Add line breaks
        $processed_output .= $line . "\n";
    }
    
    print &ui_textarea("logs", $processed_output, 25, 120, undef, 1);
} else {
    print "<p>No logs available or PM2 process not found.</p>";
}

# Action buttons
print &ui_buttons_start();
my @buttons = ("<a href='logs.cgi?id=$id&name=$name&lines=$lines&error=$show_error'>Refresh Logs</a>");
if ($id ne 'all') {
    push @buttons, "<a href='action.cgi?action=restart&id=$id'>Restart Process</a>";
    push @buttons, "<a href='action.cgi?action=stop&id=$id'>Stop Process</a>";
}
print &ui_buttons_row(\@buttons);
print &ui_buttons_end();

&ui_print_footer("", "Return to module index");
