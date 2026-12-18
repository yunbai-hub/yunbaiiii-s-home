import os
from pypinyin import pinyin, Style
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
DEFAULT_INPUT_FILE = os.path.join(DATA_DIR, 'id_numbers.txt')
DEFAULT_OUTPUT_FILE = os.path.join(DATA_DIR, 'sorted_id_numbers.txt')

# 行政区划映射（只前2位省份）
province_map = {
    '11': '北京市',
    '12': '天津市',
    '13': '河北省',
    '14': '山西省',
    '15': '内蒙古自治区',
    '21': '辽宁省',
    '22': '吉林省',
    '23': '黑龙江省',
    '31': '上海市',
    '32': '江苏省',
    '33': '浙江省',
    '34': '安徽省',
    '35': '福建省',
    '36': '江西省',
    '37': '山东省',
    '41': '河南省',
    '42': '湖北省',
    '43': '湖南省',
    '44': '广东省',
    '45': '广西壮族自治区',
    '46': '海南省',
    '50': '重庆市',
    '51': '四川省',
    '52': '贵州省',
    '53': '云南省',
    '54': '西藏自治区',
    '61': '陕西省',
    '62': '甘肃省',
    '63': '青海省',
    '64': '宁夏回族自治区',
    '65': '新疆维吾尔自治区',
}


def get_pinyin_abbr(name):
    """获取拼音缩写（首字母）"""
    py = pinyin(name, style=Style.FIRST_LETTER)
    return ''.join([p[0] for p in py]).upper()


def get_birth_date(id_num):
    """从身份证号提取出生日期"""
    birth_str = id_num[6:14]
    try:
        return datetime.strptime(birth_str, "%Y%m%d")
    except ValueError:
        return None


def get_age(birth_date):
    """计算年龄（截至2026年）"""
    current_year = 2026  # 假设当前年份为2026年
    return current_year - birth_date.year


def get_gender(id_num):
    """获取性别（第17位奇数为男，偶数为女）"""
    gender_code = int(id_num[16])
    return "男" if gender_code % 2 == 1 else "女"


def is_valid_birth_year(birth_date):
    """验证出生年份是否在合理范围内（1920-2026）"""
    return 1920 <= birth_date.year <= 2026


def sort_id_numbers(input_file=DEFAULT_INPUT_FILE, output_file=DEFAULT_OUTPUT_FILE):
    """主函数：读取、筛选、排序身份证号"""
    valid_id_numbers = []

    # 读取并筛选数据
    with open(input_file, 'r', encoding='utf-8') as f:
        for line in f:
            id_num = line.strip()

            # 验证身份证号长度
            if len(id_num) != 18:
                continue

            # 提取出生日期
            birth_date = get_birth_date(id_num)
            if not birth_date:
                continue

            # 验证出生年份
            if not is_valid_birth_year(birth_date):
                continue

            valid_id_numbers.append(id_num)

    if not valid_id_numbers:
        print("没有找到符合条件的身份证号")
        return

    # 整体排序（不分性别）
    valid_id_numbers.sort(key=lambda x: (
        get_pinyin_abbr(province_map.get(x[:2], '未知')),
        x[6:14],  # 出生日期
        x[14:]  # 后四位
    ))

    # 按性别分组
    male_ids = []
    female_ids = []

    for id_num in valid_id_numbers:
        if get_gender(id_num) == "男":
            male_ids.append(id_num)
        else:
            female_ids.append(id_num)

    # 分别对男性和女性排序（使用相同的排序规则）
    male_ids.sort(key=lambda x: (
        get_pinyin_abbr(province_map.get(x[:2], '未知')),
        x[6:14],  # 出生日期
        x[14:]  # 后四位
    ))

    female_ids.sort(key=lambda x: (
        get_pinyin_abbr(province_map.get(x[:2], '未知')),
        x[6:14],  # 出生日期
        x[14:]  # 后四位
    ))

    # 输出结果
    with open(output_file, 'w', encoding='utf-8') as f:
        # 写入整体排序结果
        f.write("=== 整体排序结果（按地区→出生日期→后四位） ===\n")
        f.write(f"总计：{len(valid_id_numbers)} 个有效身份证号\n")
        f.write(f"男性：{len(male_ids)} 人 | 女性：{len(female_ids)} 人\n\n")

        for idx, id_num in enumerate(valid_id_numbers, 1):
            birth_date = get_birth_date(id_num)
            age = get_age(birth_date)
            gender = get_gender(id_num)
            province = province_map.get(id_num[:2], '未知地区')

            f.write(f"{idx:4d}. {id_num} | {province} | {gender} | {birth_date.strftime('%Y-%m-%d')} | {age}岁\n")

        # 写入男性排序结果
        f.write("\n\n=== 男性排序结果 ===\n")
        for idx, id_num in enumerate(male_ids, 1):
            birth_date = get_birth_date(id_num)
            age = get_age(birth_date)
            province = province_map.get(id_num[:2], '未知地区')

            f.write(f"{idx:4d}. {id_num} | {province} | {birth_date.strftime('%Y-%m-%d')} | {age}岁\n")

        # 写入女性排序结果
        f.write("\n\n=== 女性排序结果 ===\n")
        for idx, id_num in enumerate(female_ids, 1):
            birth_date = get_birth_date(id_num)
            age = get_age(birth_date)
            province = province_map.get(id_num[:2], '未知地区')

            f.write(f"{idx:4d}. {id_num} | {province} | {birth_date.strftime('%Y-%m-%d')} | {age}岁\n")

    print(f"处理完成！有效身份证号：{len(valid_id_numbers)} 个")
    print(f"已保存到文件：{output_file}")


def generate_sample_data(output_file=DEFAULT_INPUT_FILE):
    """生成示例数据用于测试"""
    sample_ids = [
        "110101199001011234",  # 北京，男，1990年出生
        "110101199002021235",  # 北京，女，1990年出生
        "310101200001012345",  # 上海，男，2000年出生
        "310101200002022346",  # 上海，女，2000年出生
        "440101198512314567",  # 广东，男，1985年出生
        "440101198602284568",  # 广东，女，1986年出生
        "330101199512123456",  # 浙江，男，1995年出生
        "330101199612123457",  # 浙江，女，1996年出生
        "500101191901011111",  # 重庆，男，1919年出生（将被过滤）
        "500101202701011111",  # 重庆，男，2027年出生（将被过滤）
    ]

    with open(output_file, 'w', encoding='utf-8') as f:
        for id_num in sample_ids:
            f.write(id_num + '\n')

    print(f"示例数据已生成到 {output_file}")


if __name__ == "__main__":
    # 可以选择生成示例数据或直接处理
    generate_sample = input("是否生成示例数据？(y/n): ").lower() == 'y'

    if generate_sample:
        generate_sample_data()

    # 执行主函数
    sort_id_numbers()