#!/usr/bin/perl
# module_info.pl
# Returns information about this module

do 'pm2-lib.pl';

sub module_info
{
return ( 'desc' => 'PM2 Process Manager',
         'version' => '2.0',
         'category' => 'system' );
}
