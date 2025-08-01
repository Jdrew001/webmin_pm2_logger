#!/usr/bin/perl
use strict;
use warnings;
use WebminCore;
use CGI;

# Initialize CGI and config
my $q = CGI->new;
&init_config();

# Set content type for JSON response
print "Content-Type: application/json\n\n";

# Get parameters
my $action = $q->param('action') || '';
my $id = $q->param('id') || '';
my $name = $q->param('name') || '';
my $lines = $q->param('lines') || '200';

my $response = {};

if ($action eq 'logs') {
    # Handle log requests
    my $log_output = "";
    
    if ($id eq 'all') {
        $log_output = `pm2 logs --lines $lines --nostream 2>/dev/null`;
    } else {
        $log_output = `pm2 logs $id --lines $lines --nostream 2>/dev/null`;
    }
    
    $response = {
        success => 1,
        data => $log_output || "No logs available",
        title => $name eq 'all' ? 'All Process Logs' : "Logs: $name (ID: $id)"
    };
    
} elsif ($action eq 'pm2-action') {
    # Handle PM2 actions
    my $pm2_action = $q->param('pm2_action') || '';
    my $result = "";
    
    if ($pm2_action eq 'restart') {
        if ($id eq 'all') {
            $result = `pm2 restart all 2>&1`;
        } else {
            $result = `pm2 restart $id 2>&1`;
        }
    } elsif ($pm2_action eq 'stop') {
        if ($id eq 'all') {
            $result = `pm2 stop all 2>&1`;
        } else {
            $result = `pm2 stop $id 2>&1`;
        }
    } elsif ($pm2_action eq 'reload') {
        if ($id eq 'all') {
            $result = `pm2 reload all 2>&1`;
        } else {
            $result = `pm2 reload $id 2>&1`;
        }
    } elsif ($pm2_action eq 'delete') {
        $result = `pm2 delete $id 2>&1`;
    }
    
    my $success = ($result !~ /error|Error|ERROR/) ? 1 : 0;
    
    $response = {
        success => $success,
        data => $result,
        title => "Action Result: " . uc($pm2_action),
        action => $pm2_action,
        process_id => $id
    };
    
} else {
    $response = {
        success => 0,
        error => "Invalid action: $action"
    };
}

# Output JSON response
use JSON;
print encode_json($response);
