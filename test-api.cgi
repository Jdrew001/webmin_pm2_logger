#!/usr/bin/perl
use strict;
use warnings;
use WebminCore;

&init_config();

# Get parameters from query string
my $query = $ENV{'QUERY_STRING'} || '';
my %params = ();
foreach my $pair (split('&', $query)) {
    my ($key, $value) = split('=', $pair, 2);
    $key =~ s/%([0-9A-Fa-f]{2})/chr(hex($1))/eg if $key;
    $value =~ s/%([0-9A-Fa-f]{2})/chr(hex($1))/eg if $value;
    $params{$key} = $value if $key;
}

my $action = $params{'action'} || 'test';

# Set content type
print "Content-Type: application/json; charset=UTF-8\n";
print "Cache-Control: no-cache, no-store, must-revalidate\n";
print "Pragma: no-cache\n";
print "Expires: 0\n";
print "\n";

my $timestamp = localtime();

if ($action eq 'ping') {
    # Simple ping test
    print qq|{"status": "success", "message": "API ping successful", "timestamp": "$timestamp"}|;
} elsif ($action eq 'generate-logs') {
    # Generate some test log entries by calling pm2 commands
    my $test_output = `pm2 list 2>&1`;
    print qq|{"status": "success", "message": "Test logs generated", "timestamp": "$timestamp", "output": "$test_output"}|;
} else {
    # Default test response
    print qq|{"status": "success", "message": "Test API endpoint hit", "timestamp": "$timestamp", "action": "$action"}|;
}
