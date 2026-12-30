#!/usr/bin/env python3
"""Phone Number Scanner - Phone number analysis and validation"""

import re
import json


class PhoneScanner:
    """Phone number analysis utilities"""
    
    @staticmethod
    def validate_number(phone):
        """Validate phone number format"""
        # Remove all non-digit characters
        digits = re.sub(r'\D', '', phone)
        
        # Check if it's a valid length (7-15 digits typically)
        if len(digits) < 7 or len(digits) > 15:
            return {
                'valid': False,
                'digits': digits,
                'country_code': None,
                'number': phone
            }
        
        # Simple country code detection
        country_code = None
        if digits.startswith('1') and len(digits) == 11:
            country_code = 'US/Canada'
        elif digits.startswith('44') and len(digits) >= 10:
            country_code = 'UK'
        elif digits.startswith('91') and len(digits) >= 10:
            country_code = 'India'
        elif digits.startswith('33') and len(digits) >= 10:
            country_code = 'France'
        elif digits.startswith('39') and len(digits) >= 10:
            country_code = 'Italy'
        elif digits.startswith('49') and len(digits) >= 10:
            country_code = 'Germany'
        elif digits.startswith('81') and len(digits) >= 10:
            country_code = 'Japan'
        elif digits.startswith('55') and len(digits) >= 10:
            country_code = 'Brazil'
        elif digits.startswith('61') and len(digits) >= 10:
            country_code = 'Australia'
        elif digits.startswith('52') and len(digits) >= 10:
            country_code = 'Mexico'
        elif digits.startswith('54') and len(digits) >= 10:
            country_code = 'Argentina'
        elif digits.startswith('56') and len(digits) >= 10:
            country_code = 'Chile'
        elif digits.startswith('57') and len(digits) >= 10:
            country_code = 'Colombia'
        elif digits.startswith('51') and len(digits) >= 10:
            country_code = 'Peru'
        elif digits.startswith('55') and len(digits) >= 10:
            country_code = 'Brazil'
        elif digits.startswith('54') and len(digits) >= 10:
            country_code = 'Argentina'
        elif digits.startswith('56') and len(digits) >= 10:
            country_code = 'Chile'
        elif digits.startswith('57') and len(digits) >= 10:
            country_code = 'Colombia'
        elif digits.startswith('51') and len(digits) >= 10:
            country_code = 'Peru'
        elif digits.startswith('62') and len(digits) >= 10:
            country_code = 'Indonesia'
        elif digits.startswith('63') and len(digits) >= 10:
            country_code = 'Philippines'
        elif digits.startswith('84') and len(digits) >= 10:
            country_code = 'Vietnam'
        elif digits.startswith('985') and len(digits) >= 10:
            country_code = 'Morocco'
        elif digits.startswith('20') and len(digits) >= 10:
            country_code = 'Egypt'
        elif digits.startswith('212') and len(digits) >= 10:
            country_code = 'Morocco'
        elif digits.startswith('216') and len(digits) >= 10:
            country_code = 'Tunisia'
        elif digits.startswith('218') and len(digits) >= 10:
            country_code = 'Libya'
        elif digits.startswith('220') and len(digits) >= 10:
            country_code = 'Gambia'
        elif digits.startswith('221') and len(digits) >= 10:
            country_code = 'Senegal'
        elif digits.startswith('222') and len(digits) >= 10:
            country_code = 'Mauritania'
        elif digits.startswith('223') and len(digits) >= 10:
            country_code = 'Mali'
        elif digits.startswith('224') and len(digits) >= 10:
            country_code = 'Guinea'
        elif digits.startswith('225') and len(digits) >= 10:
            country_code = 'Ivory Coast'
        elif digits.startswith('226') and len(digits) >= 10:
            country_code = 'Burkina Faso'
        elif digits.startswith('227') and len(digits) >= 10:
            country_code = 'Niger'
        elif digits.startswith('228') and len(digits) >= 10:
            country_code = 'Mali'
        elif digits.startswith('229') and len(digits) >= 10:
            country_code = 'Benin'
        elif digits.startswith('230') and len(digits) >= 10:
            country_code = 'Mauritius'
        elif digits.startswith('231') and len(digits) >= 10:
            country_code = 'Liberia'
        elif digits.startswith('232') and len(digits) >= 10:
            country_code = 'Sierra Leone'
        elif digits.startswith('233') and len(digits) >= 10:
            country_code = 'Ghana'
        elif digits.startswith('234') and len(digits) >= 10:
            country_code = 'Nigeria'
        elif digits.startswith('235') and len(digits) >= 10:
            country_code = 'Chad'
        elif digits.startswith('236') and len(digits) >= 10:
            country_code = 'Central African Republic'
        elif digits.startswith('237') and len(digits) >= 10:
            country_code = 'Cameroon'
        elif digits.startswith('238') and len(digits) >= 10:
            country_code = 'Republic of Congo'
        elif digits.startswith('239') and len(digits) >= 10:
            country_code = 'Democratic Republic of Congo'
        elif digits.startswith('240') and len(digits) >= 10:
            country_code = 'Equatorial Guinea'
        elif digits.startswith('241') and len(digits) >= 10:
            country_code = 'Gabon'
        elif digits.startswith('242') and len(digits) >= 10:
            country_code = 'Congo'
        elif digits.startswith('243') and len(digits) >= 10:
            country_code = 'Democratic Republic of Congo'
        elif digits.startswith('244') and len(digits) >= 10:
            country_code = 'Angola'
        elif digits.startswith('245') and len(digits) >= 10:
            country_code = 'Cape Verde'
        elif digits.startswith('246') and len(digits) >= 10:
            country_code = 'Falkland Islands'
        elif digits.startswith('247') and len(digits) >= 10:
            country_code = 'Faroe Islands'
        elif digits.startswith('248') and len(digits) >= 10:
            country_code = 'Seychelles'
        elif digits.startswith('249') and len(digits) >= 10:
            country_code = 'Sudan'
        elif digits.startswith('250') and len(digits) >= 10:
            country_code = 'Rwanda'
        elif digits.startswith('251') and len(digits) >= 10:
            country_code = 'Ethiopia'
        elif digits.startswith('252') and len(digits) >= 10:
            country_code = 'Somalia'
        elif digits.startswith('253') and len(digits) >= 10:
            country_code = 'Djibouti'
        elif digits.startswith('254') and len(digits) >= 10:
            country_code = 'Kenya'
        elif digits.startswith('255') and len(digits) >= 10:
            country_code = 'Tanzania'
        elif digits.startswith('256') and len(digits) >= 10:
            country_code = 'Uganda'
        elif digits.startswith('257') and len(digits) >= 10:
            country_code = 'Rwanda'
        elif digits.startswith('258') and len(digits) >= 10:
            country_code = 'Mozambique'
        elif digits.startswith('259') and len(digits) >= 10:
            country_code = 'Madagascar'
        elif digits.startswith('260') and len(digits) >= 10:
            country_code = 'Zambia'
        elif digits.startswith('261') and len(digits) >= 10:
            country_code = 'Madagascar'
        elif digits.startswith('262') and len(digits) >= 10:
            country_code = 'Comoros'
        elif digits.startswith('263') and len(digits) >= 10:
            country_code = 'Zimbabwe'
        elif digits.startswith('264') and len(digits) >= 10:
            country_code = 'Namibia'
        elif digits.startswith('265') and len(digits) >= 10:
            country_code = 'Malawi'
        elif digits.startswith('266') and len(digits) >= 10:
            country_code = 'Lesotho'
        elif digits.startswith('267') and len(digits) >= 10:
            country_code = 'Botswana'
        elif digits.startswith('268') and len(digits) >= 10:
            country_code = 'Swaziland'
        elif digits.startswith('269') and len(digits) >= 10:
            country_code = 'South Africa'
        else:
            country_code = 'Unknown'
        
        return {
            'valid': len(digits) >= 7 and len(digits) <= 15,
            'digits': digits,
            'country_code': country_code,
            'number': phone
        }
    
    @staticmethod
    def basic_info(phone):
        """Get basic phone number information"""
        return PhoneScanner.validate_number(phone)