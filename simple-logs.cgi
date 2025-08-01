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

my $id = $params{'id'} || '';
my $name = $params{'name'} || '';
my $lines = $params{'lines'} || '200';

# Set content type
print "Content-Type: text/plain\n\n";

my $log_output = "";

if ($id eq 'all') {
    # Show logs for all processes
    $log_output = `pm2 logs --lines $lines --nostream 2>/dev/null`;
} else {
    # Show logs for specific process
    $log_output = `pm2 logs $id --lines $lines --nostream 2>/dev/null`;
}

print $log_output || "No logs available or PM2 process not found.";
